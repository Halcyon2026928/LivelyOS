package io.github.halcyon2026928.gt8plivelyos;

import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.util.Log;

import io.github.libxposed.api.XposedInterface;
import io.github.libxposed.api.XposedModule;

import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 贴边/灵动任务保活（① 最小版，移植自 Hoerire/Free 的 FloatKeepAliveHook）。
 *
 * 只做两件事：
 * 1. 生命周期/可见性：浮标列表里的任务不走 makeInvisible / 停到 STOPPING·STOPPED /
 *    addToStopping；暂停调度不发给客户端，但服务端用 activityPaused 补完暂停流程，
 *    并把 record 写回 mPausingActivity，避免状态机不一致。
 * 2. 冻结/省电豁免：进浮标期间加 Doze 白名单与 Hans 自定义白名单；Hans 与底层
 *    Process/CachedAppOptimizer 的冻结调用按 uid/pid/包名命中即跳过。
 *
 * 未包含（后续档位再补）：游戏/非游戏可见分流、系统状态伪装（isInteractive/
 * isKeyguardLocked/Display state/关屏广播/音频焦点）、旋转与解锁防露窗守卫、诊断探针。
 */
final class KeepAliveHook {

    private static final String TAG = "LivelyPort";

    private static final String RECORD_CLASS = "com.android.server.wm.ActivityRecord";
    private static final String TASK_FRAGMENT_CLASS = "com.android.server.wm.TaskFragment";
    private static final String FLOAT_HANDLE_CONTROLLER_CLASS =
            "com.android.server.wm.FloatHandleController";
    private static final String HANS_MANAGER_CLASS = "com.android.server.am.OplusHansManager";
    private static final String[] LOW_FREEZE_CLASSES = {
            "android.os.Process",
            "com.android.server.am.CachedAppOptimizer"
    };
    private static final Set<String> STOP_STATES =
            new HashSet<>(Arrays.asList("STOPPING", "STOPPED"));

    private final XposedModule module;
    private final ClassLoader serverLoader;

    private Method controllerGetInstance;
    private Method controllerIsInFloatingList;

    /** taskId -> ActivityRecord（弱引用，保活判定与冻结识别共用）。 */
    private final ConcurrentHashMap<Integer, WeakReference<Object>> records =
            new ConcurrentHashMap<>();
    /** 已加豁免的包名 -> userId。 */
    private final ConcurrentHashMap<String, Integer> exemptedPackages =
            new ConcurrentHashMap<>();
    private final ExecutorService exemptExecutor = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "lively-exempt");
        t.setDaemon(true);
        return t;
    });
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean exemptSweepScheduled;

    private boolean hansResolved;
    private Method hansInstanceMethod;
    private Method hansAddMethod;
    private Method hansRemoveMethod;
    private Object deviceIdleControllerCache;

    KeepAliveHook(XposedModule module, ClassLoader serverLoader) {
        this.module = module;
        this.serverLoader = serverLoader;
    }

    void install() {
        Class<?> recordClass = load(RECORD_CLASS);
        if (recordClass == null) {
            log(Log.WARN, "KEEP_ALIVE_RECORD_UNAVAILABLE");
            return;
        }
        resolveController();
        resolveHans();

        installWithoutVisibility(recordClass);
        installVisibleRequested(recordClass);
        installSetVisibilityGuard(recordClass);
        installStateGuard(recordClass);
        installStopGuard(recordClass);
        installPauseSkip(recordClass);
        installPauseTimeout(recordClass);

        installHansFreezeGuard();
        installLowLevelFreezeGuard();

        exemptExecutor.execute(this::sweepExemptions);
        log(Log.INFO, "KEEP_ALIVE_HOOK_INSTALLED");
    }

    // ==================== A. 生命周期 / 可见性 ====================

    private void installWithoutVisibility(Class<?> recordClass) {
        Method m = findMethod(recordClass, "makeInvisible");
        if (m == null) {
            log(Log.WARN, "KEEP_ALIVE_NO_MAKE_INVISIBLE");
            return;
        }
        module.hook(m)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> shouldKeepVisible(chain.getThisObject()) ? null : chain.proceed());
    }

    private void installVisibleRequested(Class<?> recordClass) {
        Method m = findMethod(recordClass, "setVisibleRequested", boolean.class);
        if (m == null) {
            log(Log.WARN, "KEEP_ALIVE_NO_VISIBLE_REQUESTED");
            return;
        }
        module.hook(m)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> {
                    Object record = chain.getThisObject();
                    if (shouldKeep(record)) {
                        return chain.proceed(new Object[]{Boolean.TRUE});
                    }
                    return chain.proceed();
                });
    }

    private void installSetVisibilityGuard(Class<?> recordClass) {
        List<Method> methods = methodsByNameWalk(recordClass, "setVisibility");
        boolean hooked = false;
        for (Method m : methods) {
            if (m.getParameterCount() != 1 || m.getParameterTypes()[0] != boolean.class) {
                continue;
            }
            hooked = true;
            module.hook(m)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> {
                        Object record = chain.getThisObject();
                        if (shouldKeep(record)) {
                            return chain.proceed(new Object[]{Boolean.TRUE});
                        }
                        return chain.proceed();
                    });
        }
        if (!hooked) {
            log(Log.WARN, "KEEP_ALIVE_NO_SET_VISIBILITY");
        }
    }

    private void installStateGuard(Class<?> recordClass) {
        Method m = findMethod(recordClass, "setState",
                load(RECORD_CLASS + "$State"), String.class);
        if (m == null) {
            log(Log.WARN, "KEEP_ALIVE_NO_SET_STATE");
            return;
        }
        module.hook(m)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> {
                    Object record = chain.getThisObject();
                    Object state = chain.getArg(0);
                    String name = state instanceof Enum ? ((Enum<?>) state).name() : null;
                    if (name != null && STOP_STATES.contains(name) && shouldKeep(record)) {
                        return null;
                    }
                    return chain.proceed();
                });
    }

    private void installStopGuard(Class<?> recordClass) {
        List<Method> overloads = methodsByNameWalk(recordClass, "addToStopping");
        overloads.removeIf(m -> m.getReturnType() != void.class);
        if (overloads.isEmpty()) {
            log(Log.WARN, "KEEP_ALIVE_NO_ADD_TO_STOPPING");
            return;
        }
        int index = 0;
        for (Method m : overloads) {
            final int i = index++;
            module.hook(m)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> shouldKeep(chain.getThisObject()) ? null : chain.proceed());
        }
    }

    private void installPauseSkip(Class<?> recordClass) {
        Class<?> fragmentClass = load(TASK_FRAGMENT_CLASS);
        if (fragmentClass == null) {
            log(Log.WARN, "KEEP_ALIVE_NO_TASK_FRAGMENT");
            return;
        }
        List<Method> methods = methodsByNameWalk(fragmentClass, "schedulePauseActivity");
        methods.removeIf(m -> !Arrays.asList(m.getParameterTypes()).contains(recordClass));
        if (methods.isEmpty()) {
            log(Log.WARN, "KEEP_ALIVE_NO_SCHEDULE_PAUSE");
            return;
        }
        for (Method m : methods) {
            module.hook(m)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> {
                        Object record = null;
                        for (Object arg : chain.getArgs()) {
                            if (recordClass.isInstance(arg)) {
                                record = arg;
                                break;
                            }
                        }
                        if (record != null && shouldKeep(record) && scheduleFakePause(record)) {
                            markPausing(chain.getThisObject(), record);
                            return null;
                        }
                        return chain.proceed();
                    });
        }
    }

    private void installPauseTimeout(Class<?> recordClass) {
        Method m = findMethod(recordClass, "schedulePauseTimeout");
        if (m == null) {
            return;
        }
        module.hook(m)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> shouldKeep(chain.getThisObject()) ? null : chain.proceed());
    }

    /** 服务端补完暂停：post activityPaused(token)，让 AMS 完成暂停并继续恢复下一个应用。 */
    private boolean scheduleFakePause(Object record) {
        try {
            Object atm = readField(record, "mAtmService");
            if (atm == null) {
                return false;
            }
            Object controller = readField(atm, "mActivityClientController");
            if (controller == null) {
                return false;
            }
            Object handlerObj = readField(atm, "mH");
            if (!(handlerObj instanceof Handler)) {
                return false;
            }
            Object token = readField(record, "token");
            if (!(token instanceof IBinder)) {
                return false;
            }
            Method paused = controller.getClass()
                    .getDeclaredMethod("activityPaused", IBinder.class);
            paused.setAccessible(true);
            IBinder binder = (IBinder) token;
            ((Handler) handlerObj).post(() -> {
                try {
                    paused.invoke(controller, binder);
                } catch (Throwable t) {
                    log(Log.WARN, "KEEP_ALIVE_FAKE_PAUSE_FAILED", t);
                }
            });
            return true;
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_FAKE_PAUSE_UNAVAILABLE", t);
            return false;
        }
    }

    private void markPausing(Object fragment, Object record) {
        if (fragment == null || record == null) {
            return;
        }
        Class<?> type = fragment.getClass();
        while (type != null) {
            try {
                Field f = type.getDeclaredField("mPausingActivity");
                f.setAccessible(true);
                f.set(fragment, record);
                return;
            } catch (NoSuchFieldException ignored) {
                type = type.getSuperclass();
            } catch (Throwable t) {
                return;
            }
        }
    }

    // ==================== B. 冻结 / 省电豁免 ====================

    private void exemptFloat(Object record) {
        String pkg = str(readField(record, "packageName"));
        if (pkg.isEmpty()) {
            return;
        }
        Integer userId = asInt(readField(record, "mUserId"));
        if (userId == null) {
            userId = 0;
        }
        if (exemptedPackages.putIfAbsent(pkg, userId) != null) {
            return;
        }
        final String packageName = pkg;
        exemptExecutor.execute(() -> {
            if (deviceIdleCall("addPowerSaveWhitelistApp", packageName)) {
                log(Log.INFO, "KEEP_ALIVE_EXEMPT_" + packageName);
            }
            hansCustomWhite(packageName, true);
        });
        scheduleExemptSweep();
    }

    private void scheduleExemptSweep() {
        synchronized (this) {
            if (exemptSweepScheduled) {
                return;
            }
            exemptSweepScheduled = true;
        }
        handler.postDelayed(() -> {
            synchronized (this) {
                exemptSweepScheduled = false;
            }
            exemptExecutor.execute(this::sweepExemptions);
        }, 60_000L);
    }

    private void sweepExemptions() {
        Set<String> stillFloating = new HashSet<>();
        for (Map.Entry<Integer, WeakReference<Object>> entry : records.entrySet()) {
            Object record = entry.getValue().get();
            if (record != null && isFloating(entry.getKey())) {
                String pkg = str(readField(record, "packageName"));
                if (!pkg.isEmpty()) {
                    stillFloating.add(pkg);
                }
            }
        }
        for (String pkg : new ArrayList<>(exemptedPackages.keySet())) {
            if (!stillFloating.contains(pkg)) {
                exemptedPackages.remove(pkg);
                deviceIdleCall("removePowerSaveWhitelistApp", pkg);
                hansCustomWhite(pkg, false);
            }
        }
        if (!exemptedPackages.isEmpty()) {
            scheduleExemptSweep();
        }
    }

    private boolean deviceIdleCall(String method, String pkg) {
        Object iface = deviceIdleController();
        if (iface == null) {
            return false;
        }
        try {
            Method m = iface.getClass().getMethod(method, String.class);
            m.invoke(iface, pkg);
            return true;
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_IDLE_CALL_FAILED_" + method + "_" + pkg, t);
            return false;
        }
    }

    private Object deviceIdleController() {
        if (deviceIdleControllerCache != null) {
            return deviceIdleControllerCache;
        }
        try {
            Class<?> sm = Class.forName("android.os.ServiceManager");
            Method getService = sm.getMethod("getService", String.class);
            IBinder binder = (IBinder) getService.invoke(null, "deviceidle");
            if (binder == null) {
                return null;
            }
            Class<?> stub = Class.forName("android.os.IDeviceIdleController$Stub", false, serverLoader);
            Object iface = stub.getMethod("asInterface", IBinder.class).invoke(null, binder);
            deviceIdleControllerCache = iface;
            return iface;
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_IDLE_CONTROLLER_UNAVAILABLE", t);
            return null;
        }
    }

    private void hansCustomWhite(String pkg, boolean add) {
        resolveHans();
        Method method = add ? hansAddMethod : hansRemoveMethod;
        Method getInstance = hansInstanceMethod;
        if (method == null || getInstance == null) {
            return;
        }
        try {
            Object instance = getInstance.invoke(null);
            if (instance == null) {
                return;
            }
            Object arg = method.getParameterTypes()[0].isArray()
                    ? new String[]{pkg}
                    : new ArrayList<>(Arrays.asList(pkg));
            method.invoke(instance, arg);
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_HANS_WHITE_FAILED_" + pkg, t);
        }
    }

    private void resolveHans() {
        if (hansResolved) {
            return;
        }
        hansResolved = true;
        Class<?> type = load(HANS_MANAGER_CLASS);
        if (type == null) {
            return;
        }
        try {
            hansInstanceMethod = type.getDeclaredMethod("getInstance");
            hansInstanceMethod.setAccessible(true);
            hansAddMethod = findHansWhiteMethod(type, "addCustomizeWhiteApp");
            hansRemoveMethod = findHansWhiteMethod(type, "removeCustomizeWhiteApp");
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_HANS_API_MISSING", t);
        }
    }

    private Method findHansWhiteMethod(Class<?> type, String name) {
        List<Method> candidates = new ArrayList<>();
        candidates.addAll(Arrays.asList(type.getMethods()));
        candidates.addAll(Arrays.asList(type.getDeclaredMethods()));
        for (Method m : candidates) {
            if (m.getName().equals(name) && m.getParameterCount() == 1
                    && m.getParameterTypes()[0].isAssignableFrom(ArrayList.class)) {
                m.setAccessible(true);
                return m;
            }
        }
        for (Method m : candidates) {
            if (m.getName().equals(name) && m.getParameterCount() == 1
                    && m.getParameterTypes()[0].isArray()
                    && m.getParameterTypes()[0].getComponentType() == String.class) {
                m.setAccessible(true);
                return m;
            }
        }
        return null;
    }

    private void installHansFreezeGuard() {
        Class<?> outer = load(HANS_MANAGER_CLASS);
        if (outer == null) {
            return;
        }
        List<Class<?>> types = new ArrayList<>();
        types.add(outer);
        try {
            types.addAll(Arrays.asList(outer.getDeclaredClasses()));
        } catch (Throwable ignored) {
        }

        List<Method> freezeMethods = new ArrayList<>();
        for (Class<?> type : types) {
            for (Method m : type.getDeclaredMethods()) {
                String n = m.getName().toLowerCase();
                if (n.contains("freeze") && !n.contains("unfreeze")) {
                    m.setAccessible(true);
                    freezeMethods.add(m);
                }
            }
        }
        for (Method m : freezeMethods) {
            module.hook(m)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> {
                        Set<Integer> kept = keptFloatIdentities();
                        Set<String> pkgs = keptFloatPackages();
                        if (argContains(chain.getArgs(), kept, pkgs)) {
                            log(Log.INFO, "KEEP_ALIVE_HANS_FREEZE_SKIPPED_" + m.getName());
                            return m.getReturnType() == boolean.class ? Boolean.FALSE : null;
                        }
                        return chain.proceed();
                    });
        }

        for (Class<?> type : types) {
            for (Method m : type.getDeclaredMethods()) {
                if (!m.getName().contains("isExemptFreezeImAppByWakelock")
                        || m.getReturnType() != boolean.class || m.getParameterCount() < 1) {
                    continue;
                }
                module.hook(m)
                        .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                        .intercept(chain -> {
                            Object uidArg = chain.getArg(0);
                            Integer uid = asInt(uidArg);
                            if (uid != null && keptFloatIdentities().contains(uid)) {
                                return Boolean.TRUE;
                            }
                            return chain.proceed();
                        });
            }
        }
    }

    private void installLowLevelFreezeGuard() {
        int hooked = 0;
        for (String className : LOW_FREEZE_CLASSES) {
            Class<?> type = load(className);
            if (type == null) {
                continue;
            }
            for (Method m : type.getDeclaredMethods()) {
                String n = m.getName().toLowerCase();
                if (!n.contains("freeprocess") && !n.contains("setprocessfrozen")
                        && !n.contains("freezeapp")) {
                    continue;
                }
                if (m.getReturnType() != void.class && m.getReturnType() != boolean.class) {
                    continue;
                }
                m.setAccessible(true);
                final Method method = m;
                module.hook(m)
                        .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                        .intercept(chain -> {
                            Set<Integer> kept = keptFloatIdentities();
                            if (argContains(chain.getArgs(), kept, keptFloatPackages())) {
                                log(Log.INFO, "KEEP_ALIVE_LOW_FREEZE_SKIPPED_" + method.getName());
                                return method.getReturnType() == boolean.class ? Boolean.FALSE : null;
                            }
                            return chain.proceed();
                        });
                hooked++;
            }
        }
        log(Log.INFO, "KEEP_ALIVE_LOW_FREEZE_HOOKED_" + hooked);
    }

    // ==================== 判定与工具 ====================

    private boolean shouldKeepVisible(Object record) {
        return shouldKeep(record);
    }

    private boolean shouldKeep(Object record) {
        if (record == null) {
            return false;
        }
        if (Boolean.TRUE.equals(readField(record, "finishing"))) {
            return false;
        }
        Object task = firstField(record, "task", "mTask");
        if (task == null) {
            return false;
        }
        Integer taskId = asInt(readField(task, "mTaskId"));
        if (taskId == null || taskId <= 0) {
            return false;
        }
        if (!isFloating(taskId)) {
            return false;
        }
        records.put(taskId, new WeakReference<>(record));
        exemptFloat(record);
        return true;
    }

    private boolean isFloating(int taskId) {
        if (controllerGetInstance == null || controllerIsInFloatingList == null) {
            return false;
        }
        Object controller;
        try {
            controller = controllerGetInstance.invoke(null);
        } catch (Throwable t) {
            return false;
        }
        if (controller == null) {
            return false;
        }
        try {
            Object result = controllerIsInFloatingList.invoke(controller, taskId);
            return Boolean.TRUE.equals(result);
        } catch (Throwable t) {
            return false;
        }
    }

    private void resolveController() {
        Class<?> type = load(FLOAT_HANDLE_CONTROLLER_CLASS);
        if (type == null) {
            log(Log.WARN, "KEEP_ALIVE_CONTROLLER_UNAVAILABLE");
            return;
        }
        try {
            controllerGetInstance = type.getDeclaredMethod("getInstance");
            controllerGetInstance.setAccessible(true);
            controllerIsInFloatingList =
                    type.getDeclaredMethod("isInFloatingList", int.class);
            controllerIsInFloatingList.setAccessible(true);
        } catch (Throwable t) {
            log(Log.WARN, "KEEP_ALIVE_CONTROLLER_METHOD_MISSING", t);
        }
    }

    private Set<Integer> keptFloatIdentities() {
        Set<Integer> out = new HashSet<>();
        for (Map.Entry<Integer, WeakReference<Object>> entry : records.entrySet()) {
            Object record = entry.getValue().get();
            if (record == null || !isFloating(entry.getKey())) {
                continue;
            }
            Integer uid = asInt(callNoArg(record, "getUid"));
            if (uid != null) {
                out.add(uid);
            }
            Object app = readField(record, "app");
            Integer pid = asInt(readField(app, "pid"));
            if (pid != null) {
                out.add(pid);
            }
        }
        return out;
    }

    private Set<String> keptFloatPackages() {
        Set<String> out = new HashSet<>();
        for (Map.Entry<Integer, WeakReference<Object>> entry : records.entrySet()) {
            Object record = entry.getValue().get();
            if (record == null || !isFloating(entry.getKey())) {
                continue;
            }
            String pkg = str(readField(record, "packageName"));
            if (!pkg.isEmpty()) {
                out.add(pkg);
            }
        }
        return out;
    }

    private boolean argContains(Object arg, Set<Integer> kept, Set<String> packages) {
        if (arg == null) {
            return false;
        }
        if (arg instanceof Integer) {
            return kept.contains(arg);
        }
        if (arg instanceof int[]) {
            for (int v : (int[]) arg) {
                if (kept.contains(v)) {
                    return true;
                }
            }
            return false;
        }
        if (arg instanceof Object[]) {
            for (Object item : (Object[]) arg) {
                if (argContains(item, kept, packages)) {
                    return true;
                }
            }
            return false;
        }
        if (arg instanceof Iterable) {
            for (Object item : (Iterable<?>) arg) {
                if (argContains(item, kept, packages)) {
                    return true;
                }
            }
            return false;
        }
        if (arg instanceof String) {
            return packages.contains(arg);
        }
        return false;
    }

    // ==================== 反射基础 ====================

    private Class<?> load(String name) {
        try {
            return Class.forName(name, false, serverLoader);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private Field findField(Class<?> type, String name) {
        Class<?> current = type;
        while (current != null) {
            try {
                Field f = current.getDeclaredField(name);
                f.setAccessible(true);
                return f;
            } catch (NoSuchFieldException ignored) {
                current = current.getSuperclass();
            }
        }
        return null;
    }

    private Object readField(Object instance, String name) {
        if (instance == null) {
            return null;
        }
        Field f = findField(instance.getClass(), name);
        if (f == null) {
            return null;
        }
        try {
            return f.get(instance);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private Object firstField(Object instance, String... names) {
        for (String name : names) {
            Object v = readField(instance, name);
            if (v != null) {
                return v;
            }
        }
        return null;
    }

    private Method findMethod(Class<?> type, String name, Class<?>... paramTypes) {
        Class<?> current = type;
        while (current != null) {
            try {
                Method m = current.getDeclaredMethod(name, paramTypes);
                m.setAccessible(true);
                return m;
            } catch (Throwable ignored) {
                current = current.getSuperclass();
            }
        }
        try {
            Method m = type.getMethod(name, paramTypes);
            m.setAccessible(true);
            return m;
        } catch (Throwable ignored) {
            return null;
        }
    }

    private List<Method> methodsByNameWalk(Class<?> type, String name) {
        List<Method> out = new ArrayList<>();
        Class<?> current = type;
        while (current != null) {
            for (Method m : current.getDeclaredMethods()) {
                if (m.getName().equals(name)) {
                    m.setAccessible(true);
                    out.add(m);
                }
            }
            current = current.getSuperclass();
        }
        return out;
    }

    private Object callNoArg(Object instance, String name) {
        if (instance == null) {
            return null;
        }
        Method m = findMethod(instance.getClass(), name);
        if (m == null) {
            return null;
        }
        try {
            return m.invoke(instance);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static Integer asInt(Object value) {
        if (value instanceof Integer) {
            return (Integer) value;
        }
        if (value instanceof Number) {
            return ((Number) value).intValue();
        }
        return null;
    }

    private static String str(Object value) {
        return value == null ? "" : String.valueOf(value);
    }

    private void log(int priority, String code) {
        module.log(priority, TAG, code);
    }

    private void log(int priority, String code, Throwable t) {
        module.log(priority, TAG, code, t);
    }
}
