package io.github.halcyon2026928.gt8plivelyos;

import android.content.Context;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.content.res.Resources;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.util.Log;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

import io.github.libxposed.api.XposedInterface;
import io.github.libxposed.api.XposedModule;
import io.github.libxposed.api.XposedModuleInterface;

public final class ModuleEntry extends XposedModule {
    private static final String TAG = "LivelyPort";
    private static final String SYSTEMUI = "com.android.systemui";
    private static final String LAUNCHER = "com.android.launcher";
    private static final String MENU_TITLE = "后台运行";
    private static final String MODULE_PKG = "io.github.halcyon2026928.gt8plivelyos";
    private static final int EVENT_LIVELY_RUN = 2006;
    private static final int EVENT_MENU_STATE = 0x7dc;
    private static volatile java.lang.ref.WeakReference<Object> sMenuManager;

    private volatile boolean mSystemUiHooksInstalled;
    private volatile boolean mLauncherHooksInstalled;

    @Override
    public void onModuleLoaded(XposedModuleInterface.ModuleLoadedParam param) {
        log(Log.INFO, TAG, "module loaded: process=" + param.getProcessName()
                + ", framework=" + getFrameworkName() + " " + getFrameworkVersion());
    }

    @Override
    public void onSystemServerStarting(XposedModuleInterface.SystemServerStartingParam param) {
        try {
            log(Log.INFO, TAG, "system_server starting, installing keep-alive hooks");
            new KeepAliveHook(this, param.getClassLoader()).install();
        } catch (Throwable t) {
            log(Log.ERROR, TAG, "keep-alive install failed", t);
        }
        try {
            log(Log.INFO, TAG, "system_server starting, installing volume key hooks");
            new VolumeKeyHook(this, param.getClassLoader()).install();
        } catch (Throwable t) {
            log(Log.ERROR, TAG, "volume key install failed", t);
        }
        try {
            log(Log.INFO, TAG, "system_server starting, installing free-window hooks");
            io.github.halcyon2026928.gt8plivelyos.fw.XposedBridge.attach(this, param.getClassLoader());
            new io.github.halcyon2026928.gt8plivelyos.fw.FreeWindowHook().handleLoadPackage(
                    new io.github.halcyon2026928.gt8plivelyos.fw.XC_LoadPackage.LoadPackageParam(
                            "android", param.getClassLoader(), "android", true));
            log(Log.INFO, TAG, "free-window hooks installed");
        } catch (Throwable t) {
            log(Log.ERROR, TAG, "free-window install failed", t);
        }
        try {
            log(Log.INFO, TAG, "system_server starting, installing lively probe hooks");
            new io.github.halcyon2026928.gt8plivelyos.fw.LivelyProbeHook()
                    .install(param.getClassLoader());
        } catch (Throwable t) {
            log(Log.ERROR, TAG, "lively probe install failed", t);
        }
        try {
            installSlideUpIconMark(param.getClassLoader());
        } catch (Throwable t) {
            log(Log.ERROR, TAG, "slideUp icon mark install failed", t);
        }
    }

    /**
     * 上滑关闭自由小窗：把 taskId 标记成「上滑关闭」。
     *
     * <p>system_server 读不到模块 app 的开关（SELinux 拦 app 私有目录），所以这里无条件打标记，
     * 「要不要画图标页」交给 Launcher 侧判断——它读 provider / xprefs 更可靠。</p>
     */
    private void installSlideUpIconMark(ClassLoader cl) {
        Class<?> cls = io.github.halcyon2026928.gt8plivelyos.fw.XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexiblePointerHandler", cl);
        if (cls == null) {
            log(Log.WARN, TAG, "FlexiblePointerHandler not found, icon mark skipped");
            return;
        }
        java.util.Set<Method> hooked = io.github.halcyon2026928.gt8plivelyos.fw.XposedBridge.hookAllMethods(
                cls, "slideUpAndExitMini",
                new io.github.halcyon2026928.gt8plivelyos.fw.XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        try {
                            Object task = io.github.halcyon2026928.gt8plivelyos.fw.XposedHelpers
                                    .getObjectField(param.thisObject, "mTask");
                            if (task == null) return;
                            int taskId = io.github.halcyon2026928.gt8plivelyos.fw.XposedHelpers
                                    .getIntField(task, "mTaskId");
                            io.github.halcyon2026928.gt8plivelyos.card.IconTaskMarks.mark(taskId);
                        } catch (Throwable t) {
                            log(Log.WARN, TAG, "slideUp mark failed: " + t);
                        }
                    }
                });
        log(Log.INFO, TAG, "slideUp icon mark hooked: " + hooked.size());
    }

    @Override
    public void onPackageLoaded(XposedModuleInterface.PackageLoadedParam param) {
        String pkg = param.getPackageName();
        // 桌面进程：最近任务卡片的封面铺满 / 自定义卡片图（堆叠后台）。
        if (LAUNCHER.equals(pkg)) {
            synchronized (this) {
                if (mLauncherHooksInstalled) return;
                mLauncherHooksInstalled = true;
            }
            try {
                log(Log.INFO, TAG, "Launcher package loaded, installing card hooks");
                ClassLoader cl = param.getDefaultClassLoader();
                io.github.halcyon2026928.gt8plivelyos.fw.XposedBridge.attach(this, cl);
                new io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook().install(cl);
                log(Log.INFO, TAG, "Launcher card hooks installed");
            } catch (Throwable t) {
                log(Log.ERROR, TAG, "launcher hook installation failed", t);
            }
            return;
        }
        if (!SYSTEMUI.equals(pkg)) {
            return;
        }
        synchronized (this) {
            if (mSystemUiHooksInstalled) {
                return;
            }
            mSystemUiHooksInstalled = true;
            try {
                log(Log.INFO, TAG, "SystemUI package loaded, installing hooks");
                ClassLoader cl = param.getDefaultClassLoader();
                installMenuHook(cl);
                installMenuClickHook(cl);
                installMenuDismissGuard(cl);
                installAnimationHook(cl);
                installEventProbe(cl);
                log(Log.INFO, TAG, "SystemUI hooks installed");
            } catch (Throwable t) {
                log(Log.ERROR, TAG, "hook installation failed", t);
            }
        }
    }

    private void installMenuHook(ClassLoader cl) {
        Class<?> manager = findClass("com.oplus.flexibletask.menu.FlexibleMenuManager", cl);
        if (manager == null) {
            log(Log.WARN, TAG, "FlexibleMenuManager not found");
            return;
        }

        Method initPopupList = findMethod(manager, "initPopupList");
        if (initPopupList == null) {
            log(Log.WARN, TAG, "FlexibleMenuManager.initPopupList not found");
            return;
        }

        hook(initPopupList)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> {
                    Object result = chain.proceed();
                    Object self = chain.getThisObject();
                    try {
                        addLivelyMenuItem(self, cl);
                    } catch (Throwable t) {
                        log(Log.WARN, TAG, "add lively menu item failed", t);
                    }
                    // 新系统（如 C17）在 initPopupList 返回前就 setItemList(mPopupListItems)，
                    // 之后追加的项进不了窗口；这里把更新后的整份列表再塞回去一次。
                    try {
                        Object items = getField(self, "mPopupListItems");
                        if (result != null && items != null) {
                            callMethodAny(result, "setItemList", items);
                        }
                    } catch (Throwable t) {
                        log(Log.WARN, TAG, "re-apply item list failed: " + t);
                    }
                    return result;
                });
    }

    @SuppressWarnings("unchecked")
    private void addLivelyMenuItem(Object self, ClassLoader cl) throws Throwable {
        ArrayList<Object> items = (ArrayList<Object>) getField(self, "mPopupListItems");
        if (items == null) {
            return;
        }
        for (Object item : items) {
            Object title = callMethod(item, "getTitle");
            if (MENU_TITLE.equals(String.valueOf(title))) {
                return;
            }
        }

        Class<?> builderClass = findClass("com.coui.appcompat.poplist.PopupListItem$Builder", cl);
        if (builderClass == null) {
            log(Log.WARN, TAG, "PopupListItem.Builder not found");
            return;
        }
        Object builder = builderClass.getDeclaredConstructor().newInstance();
        callMethod(builder, "reset");

        ColorStateList colors = findExistingTitleColors(items);
        Drawable runIcon = loadLivelyRunIcon(self);
        if (runIcon != null) {
            callMethod(builder, "setIcon", runIcon);
        } else {
            Class<?> drawableIds = findClass("com.android.wm.shell.R$drawable", cl);
            int iconId = getStaticIntField(drawableIds, "flexible_mini_icon");
            callMethod(builder, "setIconId", iconId);
        }
        callMethod(builder, "setTitle", MENU_TITLE);
        callMethod(builder, "setIsEnable", true);
        callMethod(builder, "setForceTint", 0);
        callMethod(builder, "setTitleColorList", colors);
        callMethod(builder, "setGroupId", 1);
        items.add(callMethod(builder, "build"));
        log(Log.INFO, TAG, "added menu item: " + MENU_TITLE);
    }

    /**
     * 「后台运行」项图标：用与通知小图标同款的「手机描边 + 声波」矢量图
     * （模块资源里已有的 oplus_lively_flexible_mini_run）。
     * 资源 ID 必须按模块包去解析，不能直接塞给 SystemUI 的 Resources；
     * 再按当前深浅色染成黑/白，和菜单文字保持一致。
     */
    private Drawable loadLivelyRunIcon(Object self) {
        try {
            Object ctxObj = getField(self, "mContext");
            if (!(ctxObj instanceof Context)) {
                return null;
            }
            Context ctx = (Context) ctxObj;
            Resources moduleRes = ctx.getPackageManager().getResourcesForApplication(MODULE_PKG);
            Drawable d = moduleRes.getDrawable(R.drawable.oplus_lively_flexible_mini_run, null);
            if (d == null) {
                return null;
            }
            d = d.mutate();
            boolean night = (ctx.getResources().getConfiguration().uiMode
                    & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
            d.setTint(night ? 0xffffffff : 0xff000000);
            return d;
        } catch (Throwable t) {
            log(Log.WARN, TAG, "load module run icon failed: " + t);
            return null;
        }
    }

    private static ColorStateList findExistingTitleColors(List<?> items) {
        for (Object item : items) {
            try {
                callMethod(item, "getTitle");
                Object colors = callMethod(item, "getTitleColorList");
                if (colors instanceof ColorStateList) {
                    return (ColorStateList) colors;
                }
            } catch (Throwable ignored) {
            }
        }
        return ColorStateList.valueOf(-1);
    }

    private void installMenuClickHook(ClassLoader cl) {
        Class<?> manager = findClass("com.oplus.flexibletask.menu.FlexibleMenuManager", cl);
        if (manager == null) {
            return;
        }
        for (Method method : manager.getDeclaredMethods()) {
            if (!method.getName().contains("lambda$initListener$2")) {
                continue;
            }
            hook(method)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> handleMenuClick(chain));
        }
    }

    @SuppressWarnings("unchecked")
    private Object handleMenuClick(XposedInterface.Chain chain) throws Throwable {
        List<Object> args = chain.getArgs();
        if (args.size() < 3 || !(args.get(2) instanceof Integer)) {
            return chain.proceed();
        }
        int index = (Integer) args.get(2);
        Object self = chain.getThisObject();
        ArrayList<Object> items = (ArrayList<Object>) getField(self, "mPopupListItems");
        if (items == null || index < 0 || index >= items.size()) {
            return chain.proceed();
        }
        Object title = callMethod(items.get(index), "getTitle");
        if (!MENU_TITLE.equals(String.valueOf(title))) {
            return chain.proceed();
        }

        Bundle bundle = new Bundle();
        bundle.putBoolean("notify_event_async", true);
        callMethod(self, "notifySystemMenuEvent", EVENT_LIVELY_RUN, bundle);
        callMethod(self, "setSystemUIThreadUx", true);
        // C17 的 FlexibleMenuManager 没有 mDoMenuAnimation 字段，写它只会抛异常，按存在性写。
        setFieldIfExists(self, "mDoMenuAnimation", false);
        setFieldIfExists(self, "mHasShowMenu", false);
        Object popupWindow = getField(self, "mPopupWindow");
        if (popupWindow != null) {
            callMethod(popupWindow, "dismiss");
        }
        // 官方只在 realExeDismiss 的动画回调里把 mClicked 复位；我们自行关闭弹窗不会走到那里，
        // 若保持 true，lambda$initListener$2 入口会一直打 already clicked 并吞掉后续所有点击。
        setField(self, "mClicked", false);
        // 去掉点击"后台运行"时的 Toast（只想执行动作，不需要提示）
        log(Log.INFO, TAG, "menu event sent: " + EVENT_LIVELY_RUN);
        return null;
    }

    /**
     * 弹窗菜单关闭兜底：按住菜单项滑出菜单松手时，弹窗被直接移出窗口，
     * 但 FlexibleMenuManager 的「菜单显示中」状态没复位，system_server 侧会一直拦截底部把手上滑关闭。
     * 弹窗根视图一旦从窗口脱离（视觉消失），若管理器的 mHasShowMenu 仍为 true 就补发 0x7dc 清状态。
     */
    private void installMenuDismissGuard(ClassLoader cl) {
        Class<?> manager = findClass("com.oplus.flexibletask.menu.FlexibleMenuManager", cl);
        if (manager != null) {
            for (Method method : manager.getDeclaredMethods()) {
                if (!"showPopupWindowMenu".equals(method.getName())) {
                    continue;
                }
                hook(method)
                        .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                        .intercept(chain -> {
                            Object result = chain.proceed();
                            Object self = chain.getThisObject();
                            if (self != null) {
                                sMenuManager = new java.lang.ref.WeakReference<>(self);
                            }
                            return result;
                        });
            }
        }
        Class<?> rootView = findClass("com.coui.appcompat.poplist.COUIPopupMenuRootView", cl);
        Method detached = rootView == null ? null : findMethod(rootView, "onDetachedFromWindow");
        if (detached == null) {
            log(Log.WARN, TAG, "menu dismiss guard target not found");
            return;
        }
        hook(detached)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> {
                    Object result = chain.proceed();
                    try {
                        java.lang.ref.WeakReference<Object> ref = sMenuManager;
                        Object mgr = ref == null ? null : ref.get();
                        Object hasShow = mgr == null ? null : getField(mgr, "mHasShowMenu");
                        log(Log.INFO, TAG, "menu root detached, hasShow=" + hasShow);
                        if (Boolean.TRUE.equals(hasShow)) {
                            setFieldIfExists(mgr, "mHasShowMenu", false);
                            setFieldIfExists(mgr, "mClicked", false);
                            callMethod(mgr, "notifySystemMenuState", EVENT_MENU_STATE, null);
                            log(Log.INFO, TAG, "menu state reset after root detached");
                        }
                    } catch (Throwable t) {
                        log(Log.WARN, TAG, "menu dismiss guard failed: " + t);
                    }
                    return result;
                });
        log(Log.INFO, TAG, "menu dismiss guard installed");
    }

    private void installAnimationHook(ClassLoader cl) {
        Class<?> manager = findClass("com.oplus.flexibletask.animation.FlexibleAnimationManager", cl);
        if (manager == null) {
            return;
        }
        for (Method method : manager.getDeclaredMethods()) {
            if (!"startSpringAnimation".equals(method.getName())) {
                continue;
            }
            hook(method)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> {
                        Object[] args = chain.getArgs().toArray();
                        if (args.length > 2 && Integer.valueOf(EVENT_LIVELY_RUN).equals(args[2])) {
                            // 官方 2006 原样透传：services 侧靠它走 ExitFlexibleTaskToFloatStrategy，
                            // mNeedRun=true 才会把 FloatHandleInfo.type 置 1 得到实时画面。
                            // 改写成 2002 会退回最小化动画 + 静态快照卡片。
                            log(Log.INFO, TAG, "animation event 2006 passed through (lively)");
                        }
                        return chain.proceed(args);
                    });
        }
    }

    private void installEventProbe(ClassLoader cl) {
        Class<?> manager = findClass("com.oplus.flexibletask.FlexibleTaskManager", cl);
        if (manager == null) {
            return;
        }
        for (Method method : manager.getDeclaredMethods()) {
            if (!"notifySystemEvent".equals(method.getName())) {
                continue;
            }
            hook(method)
                    .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                    .intercept(chain -> {
                        List<Object> args = chain.getArgs();
                        if (args.size() > 1 && Integer.valueOf(EVENT_LIVELY_RUN).equals(args.get(1))) {
                            log(Log.INFO, TAG, "FlexibleTaskManager received event 2006");
                        }
                        return chain.proceed();
                    });
        }
    }

    private static Class<?> findClass(String name, ClassLoader cl) {
        try {
            return Class.forName(name, false, cl);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static Method findMethod(Class<?> clazz, String name) {
        for (Method method : clazz.getDeclaredMethods()) {
            if (name.equals(method.getName())) {
                return method;
            }
        }
        return null;
    }

    private static Field findField(Class<?> clazz, String name) throws NoSuchFieldException {
        Class<?> current = clazz;
        while (current != null) {
            try {
                Field field = current.getDeclaredField(name);
                field.setAccessible(true);
                return field;
            } catch (NoSuchFieldException ignored) {
                current = current.getSuperclass();
            }
        }
        throw new NoSuchFieldException(name);
    }

    private static Object getField(Object target, String name) throws Throwable {
        return findField(target.getClass(), name).get(target);
    }

    private static void setField(Object target, String name, Object value) throws Throwable {
        findField(target.getClass(), name).set(target, value);
    }

    /** 字段存在才写：C17 与 donor 的 FlexibleMenuManager 字段不完全一致。 */
    private static void setFieldIfExists(Object target, String name, Object value) {
        try {
            findField(target.getClass(), name).set(target, value);
        } catch (Throwable ignored) {
        }
    }

    private static int getStaticIntField(Class<?> clazz, String name) throws Throwable {
        Field field = findField(clazz, name);
        return field.getInt(null);
    }

    private static Object callMethod(Object target, String name, Object... args) throws Throwable {
        for (Method method : target.getClass().getDeclaredMethods()) {
            if (!name.equals(method.getName()) || method.getParameterCount() != args.length) {
                continue;
            }
            method.setAccessible(true);
            return method.invoke(target, args);
        }
        throw new NoSuchMethodException(target.getClass().getName() + "." + name);
    }

    /** 沿继承链找方法：setItemList 这类实现在父类 COUIPopupListWindow 上。 */
    private static Object callMethodAny(Object target, String name, Object... args) throws Throwable {
        Class<?> current = target.getClass();
        while (current != null) {
            for (Method method : current.getDeclaredMethods()) {
                if (!name.equals(method.getName()) || method.getParameterCount() != args.length) {
                    continue;
                }
                method.setAccessible(true);
                return method.invoke(target, args);
            }
            current = current.getSuperclass();
        }
        throw new NoSuchMethodException(target.getClass().getName() + "." + name);
    }

}
