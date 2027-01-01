package io.github.halcyon2026928.gt8plivelyos.fw;

import android.content.Context;
import android.content.res.Configuration;
import android.content.res.Resources;
import android.database.Cursor;
import android.graphics.Rect;
import android.graphics.Region;
import android.os.Handler;
import android.os.Looper;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * 自由小窗装饰（从灵动坞OS / freewindow 项目移植）。
 *
 * <p>只保留「自由小窗」分组的三项：隐藏窗口白条、隐藏三点菜单栏、解除最小化数量上限。
 * 后台运行（贴边保活）与灵动坞（坞窗 / 实时画面）按需求不移植，相关代码与依赖类未带入。</p>
 */
public class FreeWindowHook implements IXposedHookLoadPackage {

    private static final String TAG = "[livelyos-fw]";

    private static final String KEY_HIDE_BOTTOM_BAR = "hide_bottom_bar";
    private static final String KEY_HIDE_THREE_DOT = "hide_three_dot_menu";
    /** 首次拖动直达灵动坞。 */
    private static final String KEY_FIRST_DRAG_DOCK = "first_drag_to_dock";
    /** 解除包名 / 场景不支持限制（参考 LivelyRunHook 的 config guards + support 判定）。 */
    private static final String KEY_UNSUPPORT_SCENE = "unsupport_scene";
    /** 后台运行时长（小时），0 = 不限。 */
    private static final String KEY_LIVELY_HOURS = "lively_run_hours";
    /** 解除后台运行数量限制。 */
    private static final String KEY_LIVELY_UNLOCK_COUNT = "lively_unlock_count";
    /** 清除改为清除应用进程（官方清除只把任务退到后台冻结）。 */
    private static final String KEY_CLEAR_KILL_PROCESS = "clear_kill_process";
    /** 清除灵动窗口所有通知：开启后灵动窗口通知一律不显示，并清掉已有通知。 */
    private static final String KEY_CLEAR_LIVELY_NOTIF = "clear_lively_notification";
    /** 抓取日志：打开后所有探针（LivelyProbeHook）才开始打日志，关闭则全部静默。 */
    private static final String KEY_PROBE_CAPTURE = "probe_capture";
    /** 设置页主题模式：0=跟随系统，1=浅色，2=深色；灵动窗口取色同步使用。 */
    private static final String KEY_THEME_MODE = "theme_mode";
    private static final int THEME_FOLLOW_SYSTEM = 0;
    private static final int THEME_LIGHT = 1;
    private static final int THEME_DARK = 2;
    /** 后台运行的 应用个数 上限（官方硬编码 2，这里放到 12）。 */
    private static final int LIVELY_COUNT_LIMIT = 12;
    /** 设为 true 时会把 FlexibleTaskCaptionView 的完整视图树打印到 Xposed 日志，便于在真机上确认三点按钮的确切 id。 */
    private static final boolean DUMP_CAPTION_TREE = false;

    private boolean hideBottomBar = false;
    private boolean hideThreeDot = false;
    private boolean firstDragToDock = false;
    /** 解除包名 / 场景不支持限制开关（默认关）。 */
    private boolean unsupportScene = false;
    /** 后台运行时长（小时）；1 = 官方原逻辑，0 = 不限。 */
    private int livelyHours = 1;
    private boolean livelyUnlockCount = false;
    /** 清除时是否把卡片应用的进程一并杀掉（默认关，走官方只冻结后台）。 */
    private boolean clearKillProcess = false;
    /** 清除灵动窗口所有通知开关（默认关）。 */
    private boolean clearLivelyNotif = false;
    /** LivelyNotificationHelper 实例和发过通知的 taskId，用于开启开关时清掉旧通知。 */
    private static volatile Object sNotifyHelper;
    private static final java.util.Set<Integer> sNotifiedTaskIds =
            java.util.Collections.newSetFromMap(new java.util.concurrent.ConcurrentHashMap<Integer, Boolean>());
    /** 抓取日志开关（默认关）：关着时所有探针只挂不做任何反射和日志，基本零开销。 */
    private boolean probeCapture = false;
    private static volatile boolean sProbeCapture = false;
    /** 设置页主题模式（0 跟随系统 / 1 浅色 / 2 深色），供灵动窗口取色钩子读取。 */
    private volatile int themeMode = THEME_FOLLOW_SYSTEM;

    /** 探针总开关：探针回调每次进来先读这个静态值，关着直接返回。 */
    static boolean probeCaptureEnabled() {
        return sProbeCapture;
    }
    /** 配置是否已经从某个渠道读到过（读到后不再重复自举）。 */
    private boolean configLoaded;
    /** 落盘文件是否已经用第一次读到的有效配置自举过。 */
    private static boolean sStoreBootstrapped;

    /** provider 首查的单飞标记：上一次还没回来就不再排队。 */
    private static final java.util.concurrent.atomic.AtomicBoolean sProviderQuerying =
            new java.util.concurrent.atomic.AtomicBoolean(false);
    /** 配置查询专用后台线程 / 回主线程用的 Handler。 */
    private static Handler sConfigWorker;
    private static Handler sConfigMain;

    /** 已创建的标题栏实例（弱引用）：开关变化时用来就地刷新，不必等用户重开窗口。 */
    private static final List<java.lang.ref.WeakReference<View>> sCaptionViews = new ArrayList<>();
    /** 每个标题栏被摘掉的三点按钮记录：parent / index / child，关掉开关时原样塞回去。 */
    private static final java.util.WeakHashMap<View, RemovedCaptionChild> sRemovedCaptionChildren =
            new java.util.WeakHashMap<>();
    /** removeViewCleanly 刚摘下的视图，调用方紧接着取走存进上面的 map。 */
    private static RemovedCaptionChild sPendingRemovedChild;

    private static FreeWindowHook sInstance;
    private static ClassLoader sClassLoader;
    /** 「清除」执行前的应用快照（before/after 在同一线程里配对，用 ThreadLocal 传递）。 */
    private static final ThreadLocal<List<Object[]>> sClearKillTargets = new ThreadLocal<>();

    public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lpparam) {
        sInstance = this;
        if ("android".equals(lpparam.packageName)) {
            sClassLoader = lpparam.classLoader;
            hookSystemServer(lpparam);
        }
    }

    // ==================== 配置读取 ====================

    /** 每次创建自由小窗时重新读取开关：开关修改后重新打开自由小窗即生效，无需重启设备。 */
    private void loadConfig(Object captionView) {
        try {
            Context ctx = (Context) XposedHelpers.getObjectField(captionView, "mContext");
            loadConfigFromContext(ctx);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " loadConfig error, keep cached config: " + t.getMessage());
        }
    }

    /** 读开关的唯一入口：落盘文件权威，缺失时才退回 xprefs，再退回 provider（后台线程，异步）。 */
    private void loadConfigFromContext(Context ctx) {
        if (SettingsStore.isAuthoritative()) {
            XposedBridge.log(TAG + " config(store authoritative) -> hideBottomBar=" + hideBottomBar
                    + " hideThreeDot=" + hideThreeDot);
            return;
        }
        loadFromXSharedPrefs();
        if (configLoaded) return;
        if (ctx != null) {
            refreshConfigFromProviderAsync(ctx);
        }
    }

    /** 首次自举专用：后台线程查一次 ConfigProvider，结果回主线程落到开关字段。 */
    private void refreshConfigFromProviderAsync(final Context ctx) {
        if (!sProviderQuerying.compareAndSet(false, true)) return;
        try {
            final Context appCtx = ctx.getApplicationContext() != null ? ctx.getApplicationContext() : ctx;
            configWorker().post(new Runnable() {
                @Override
                public void run() {
                    java.util.Map<String, Integer> values = null;
                    try {
                        Cursor c = appCtx.getContentResolver()
                                .query(ConfigProvider.CONFIG_URI, null, null, null, null);
                        if (c != null) {
                            try {
                                while (c.moveToNext()) {
                                    if (values == null) values = new java.util.LinkedHashMap<>();
                                    values.put(c.getString(0), c.getInt(1));
                                }
                            } finally {
                                c.close();
                            }
                        }
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " config(provider async) fail: " + t.getMessage());
                    } finally {
                        sProviderQuerying.set(false);
                    }
                    final java.util.Map<String, Integer> snapshot = values;
                    if (snapshot == null || snapshot.isEmpty()) {
                        XposedBridge.log(TAG + " config(provider async): empty, keep cached");
                        return;
                    }
                    configMain().post(new Runnable() {
                        @Override
                        public void run() {
                            applyProviderValues(snapshot);
                        }
                    });
                }
            });
        } catch (Throwable t) {
            sProviderQuerying.set(false);
            XposedBridge.log(TAG + " config(provider async) post fail: " + t.getMessage());
        }
    }

    /** 把异步拉到的开关值落到字段（主线程执行，并顺手自举落盘）。 */
    private void applyProviderValues(java.util.Map<String, Integer> values) {
        for (java.util.Map.Entry<String, Integer> e : values.entrySet()) {
            String key = e.getKey();
            int value = e.getValue() == null ? 0 : e.getValue();
            if (KEY_HIDE_BOTTOM_BAR.equals(key)) {
                hideBottomBar = value == 1;
            } else if (KEY_HIDE_THREE_DOT.equals(key)) {
                hideThreeDot = value == 1;
            } else if (KEY_FIRST_DRAG_DOCK.equals(key)) {
                firstDragToDock = value == 1;
            } else if (KEY_UNSUPPORT_SCENE.equals(key)) {
                unsupportScene = value == 1;
            } else if (KEY_LIVELY_HOURS.equals(key)) {
                livelyHours = clampHours(value);
            } else if (KEY_LIVELY_UNLOCK_COUNT.equals(key)) {
                livelyUnlockCount = value == 1;
            } else if (KEY_CLEAR_KILL_PROCESS.equals(key)) {
                clearKillProcess = value == 1;
            } else if (KEY_CLEAR_LIVELY_NOTIF.equals(key)) {
                setClearLivelyNotif(value == 1);
            } else if (KEY_THEME_MODE.equals(key)) {
                themeMode = value == THEME_LIGHT || value == THEME_DARK ? value : THEME_FOLLOW_SYSTEM;
            }
        }
        configLoaded = true;
        bootstrapStoreOnce();
        XposedBridge.log(TAG + " config(provider async) -> hideBottomBar=" + hideBottomBar
                + " hideThreeDot=" + hideThreeDot + " firstDragToDock=" + firstDragToDock
                + " unsupportScene=" + unsupportScene
                + " livelyHours=" + livelyHours + " livelyUnlockCount=" + livelyUnlockCount
                + " clearKillProcess=" + clearKillProcess);
    }

    private static synchronized Handler configWorker() {
        if (sConfigWorker == null) {
            android.os.HandlerThread t = new android.os.HandlerThread("livelyos-fw-config");
            t.start();
            sConfigWorker = new Handler(t.getLooper());
        }
        return sConfigWorker;
    }

    private static synchronized Handler configMain() {
        if (sConfigMain == null) sConfigMain = new Handler(Looper.getMainLooper());
        return sConfigMain;
    }

    private void loadFromXSharedPrefs() {
        try {
            XSharedPreferences prefs = new XSharedPreferences(ModulePrefs.PKG, ModulePrefs.NAME);
            prefs.makeWorldReadable();
            // 没解析到任何键时保持上次读到的值，不能拿默认值覆盖。
            if (!prefs.hasData()) {
                XposedBridge.log(TAG + " config(xprefs empty, keep cached) -> hideBottomBar="
                        + hideBottomBar + " hideThreeDot=" + hideThreeDot);
                return;
            }
            hideBottomBar = prefs.getBoolean(KEY_HIDE_BOTTOM_BAR, false);
            hideThreeDot = prefs.getBoolean(KEY_HIDE_THREE_DOT, false);
            firstDragToDock = prefs.getBoolean(KEY_FIRST_DRAG_DOCK, false);
            unsupportScene = prefs.getBoolean(KEY_UNSUPPORT_SCENE, false);
            livelyHours = clampHours(prefs.getInt(KEY_LIVELY_HOURS, 1));
            livelyUnlockCount = prefs.getBoolean(KEY_LIVELY_UNLOCK_COUNT, false);
            clearKillProcess = prefs.getBoolean(KEY_CLEAR_KILL_PROCESS, false);
            setClearLivelyNotif(prefs.getBoolean(KEY_CLEAR_LIVELY_NOTIF, false));
            probeCapture = prefs.getBoolean(KEY_PROBE_CAPTURE, false);
            sProbeCapture = probeCapture;
            int tm = prefs.getInt(KEY_THEME_MODE, THEME_FOLLOW_SYSTEM);
            themeMode = tm == THEME_LIGHT || tm == THEME_DARK ? tm : THEME_FOLLOW_SYSTEM;
            configLoaded = true;
            bootstrapStoreOnce();
            XposedBridge.log(TAG + " config(xprefs readable=" + prefs.getFile().canRead()
                    + ") -> hideBottomBar=" + hideBottomBar
                    + " hideThreeDot=" + hideThreeDot
                    + " firstDragToDock=" + firstDragToDock
                    + " unsupportScene=" + unsupportScene
                    + " livelyHours=" + livelyHours
                    + " livelyUnlockCount=" + livelyUnlockCount
                    + " clearKillProcess=" + clearKillProcess);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " XSharedPreferences error: " + t.getMessage());
        }
    }

    /** 应用 system_server 落盘里的那份设置。开机 restore 和 app 每次推送都走这里，两处口径必须一致。 */
    void applyConfigFromStore(java.util.Map<String, String> map) {
        if (map == null || map.isEmpty()) return;
        hideBottomBar = boolOf(map, KEY_HIDE_BOTTOM_BAR, hideBottomBar);
        hideThreeDot = boolOf(map, KEY_HIDE_THREE_DOT, hideThreeDot);
        firstDragToDock = boolOf(map, KEY_FIRST_DRAG_DOCK, firstDragToDock);
        unsupportScene = boolOf(map, KEY_UNSUPPORT_SCENE, unsupportScene);
        livelyHours = clampHours(intOf(map, KEY_LIVELY_HOURS, livelyHours));
        livelyUnlockCount = boolOf(map, KEY_LIVELY_UNLOCK_COUNT, livelyUnlockCount);
        clearKillProcess = boolOf(map, KEY_CLEAR_KILL_PROCESS, clearKillProcess);
        setClearLivelyNotif(boolOf(map, KEY_CLEAR_LIVELY_NOTIF, clearLivelyNotif));
        probeCapture = boolOf(map, KEY_PROBE_CAPTURE, probeCapture);
        sProbeCapture = probeCapture;
        int tm = intOf(map, KEY_THEME_MODE, themeMode);
        themeMode = tm == THEME_LIGHT || tm == THEME_DARK ? tm : THEME_FOLLOW_SYSTEM;
        configLoaded = true;
        XposedBridge.log(TAG + " config(store) -> hideBottomBar=" + hideBottomBar
                + " hideThreeDot=" + hideThreeDot + " firstDragToDock=" + firstDragToDock
                + " unsupportScene=" + unsupportScene
                + " livelyHours=" + livelyHours + " livelyUnlockCount=" + livelyUnlockCount
                + " clearKillProcess=" + clearKillProcess);
        // 推送到新值后立刻刷已存在的标题栏，不必等用户重开窗口。
        refreshCaptionPolicies();
    }

    /** 当前开关快照，交给 SettingsStore 落盘用。 */
    java.util.Map<String, String> configToMap() {
        java.util.Map<String, String> map = new java.util.LinkedHashMap<>();
        map.put(KEY_HIDE_BOTTOM_BAR, String.valueOf(hideBottomBar));
        map.put(KEY_HIDE_THREE_DOT, String.valueOf(hideThreeDot));
        map.put(KEY_FIRST_DRAG_DOCK, String.valueOf(firstDragToDock));
        map.put(KEY_UNSUPPORT_SCENE, String.valueOf(unsupportScene));
        map.put(KEY_LIVELY_HOURS, String.valueOf(livelyHours));
        map.put(KEY_LIVELY_UNLOCK_COUNT, String.valueOf(livelyUnlockCount));
        map.put(KEY_CLEAR_KILL_PROCESS, String.valueOf(clearKillProcess));
        map.put(KEY_CLEAR_LIVELY_NOTIF, String.valueOf(clearLivelyNotif));
        map.put(KEY_PROBE_CAPTURE, String.valueOf(probeCapture));
        map.put(KEY_THEME_MODE, String.valueOf(themeMode));
        return map;
    }

    /** 首次自举：开机时文件里还没有东西，等第一次读到有效值就写进文件，下次开机有得读。只做一次。 */
    static void bootstrapStoreOnce() {
        if (sStoreBootstrapped) return;
        sStoreBootstrapped = true;
        try {
            SettingsStore.saveCurrent();
        } catch (Throwable t) {
            XposedBridge.log(TAG + " bootstrap settings store failed: " + t.getMessage());
        }
    }

    private static boolean boolOf(java.util.Map<String, String> map, String key, boolean def) {
        String value = map.get(key);
        if (value == null) return def;
        return "true".equalsIgnoreCase(value) || "1".equals(value);
    }

    private static int intOf(java.util.Map<String, String> map, String key, int def) {
        String value = map.get(key);
        if (value == null) return def;
        try {
            return Integer.parseInt(value.trim());
        } catch (Throwable ignored) {
            return def;
        }
    }

    /** 只认 0（不限）、1（官方默认）、2/4/8/12，别的值当默认 1 小时。 */
    private static int clampHours(int hours) {
        if (hours == 0 || hours == 1 || hours == 2 || hours == 4 || hours == 8 || hours == 12) {
            return hours;
        }
        return 1;
    }

    // ==================== 安装 ====================

    private void hookSystemServer(XC_LoadPackage.LoadPackageParam lpparam) {
        // 先把开关读进来：数量上限的 hook 装不装由 unlock_float_limit 决定。
        // system_server 落盘的那份优先：开机时 app 进程还没起，xprefs/provider 都读不到。
        try {
            SettingsStore.install(this, lpparam.classLoader);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " SettingsStore install failed: " + t.getMessage());
        }
        try {
            if (!SettingsStore.isAuthoritative()) {
                loadFromXSharedPrefs();
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " load config before hook failed: " + t.getMessage());
        }


        // 标题栏装饰：隐藏白条 + 隐藏三点菜单（点击与触摸穿透）
        try {
            Class<?> captionViewClass = XposedHelpers.findClass(
                    "com.android.server.wm.FlexibleTaskCaptionView", lpparam.classLoader);

            XposedHelpers.findAndHookMethod(captionViewClass, "initCaptionView",
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                Object thisObj = param.thisObject;
                                loadConfig(thisObj);
                                if (thisObj instanceof View) {
                                    trackCaptionView((View) thisObj);
                                }
                                applyCaptionPolicy(thisObj);
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " initCaptionView hook error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " FlexibleTaskCaptionView.initCaptionView hook success");

            // 真机取证：initCaptionView 的调用点被 AOT 内联，方法入口 hook 永远不触发。
            // 构造器不会被内联，这里在构造完成后用同一套策略收口（策略仍是原项目的 applyCaptionPolicy）。
            XposedBridge.hookAllConstructors(captionViewClass, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        Object thisObj = param.thisObject;
                        XposedBridge.log(TAG + " caption constructed: " + thisObj.getClass().getName());
                        loadConfig(thisObj);
                        if (thisObj instanceof View) {
                            trackCaptionView((View) thisObj);
                        }
                        applyCaptionPolicy(thisObj);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " caption ctor policy error: " + t.getMessage());
                    }
                }
            });
            XposedBridge.log(TAG + " FlexibleTaskCaptionView ctor hook success");

            // 第二层：拦截三点按钮区域的点击功能（开关：hide_three_dot_menu）
            hookSingleTapUpMenuBlock(captionViewClass);

            // 第三层：让触摸穿透应用（开关：hide_three_dot_menu）
            hookTouchThroughCarve(captionViewClass);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook FlexibleTaskCaptionView failed: " + t.getMessage());
        }

        // ===== 灵动窗口三项（从 GT8floatdeco 移植；机型限制 gate 按需求不带入）=====
        hookFirstDragToDock(lpparam.classLoader);
        hookUnsupportScene(lpparam.classLoader);
        hookLivelyTimeout(lpparam.classLoader);
        hookLivelyCount(lpparam.classLoader);
        hookJoinLivelyGuard(lpparam.classLoader);
        hookLimitMaxFloatNum(lpparam.classLoader);
        // 清除改为清除应用进程（参考 freewindow 的 clearAllDockApps 口径）
        hookClearToKillProcess(lpparam.classLoader);
        // 清除灵动窗口所有通知
        hookClearLivelyNotifications(lpparam.classLoader);
        // 设置页主题模式同步到灵动窗口取色
        hookLivelyTheme(lpparam.classLoader);
        // 临时取证：动画入口调用栈（定位坞窗展开时球回半隐的调用源）
        hookAnimTrace(lpparam.classLoader);
    }

    // ==================== 灵动窗口：清除所有通知 ====================

    private void hookClearLivelyNotifications(ClassLoader cl) {
        try {
            Class<?> helper = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyNotificationHelper", cl);
            XposedHelpers.findAndHookMethod(helper, "sendNotification",
                    String.class, boolean.class, int.class, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            try {
                                sNotifyHelper = param.thisObject;
                                int taskId = (Integer) param.args[2];
                                sNotifiedTaskIds.add(taskId);
                                if (!clearLivelyNotif) return;
                                XposedHelpers.callMethod(param.thisObject, "cancelNotification", taskId);
                                Object appName = param.args[0];
                                java.util.ArrayList list = (java.util.ArrayList)
                                        XposedHelpers.getObjectField(param.thisObject, "mNotifyList");
                                if (list != null) {
                                    if ((Boolean) param.args[1]) list.add(appName);
                                    else list.remove(appName);
                                }
                                param.setResult(null);
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " lively notif hook error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " LivelyNotificationHelper.sendNotification hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook LivelyNotificationHelper failed: " + t.getMessage());
        }
    }

    private void setClearLivelyNotif(boolean value) {
        boolean was = clearLivelyNotif;
        clearLivelyNotif = value;
        if (value && !was) cancelAllLivelyNotifications();
    }

    private static void cancelAllLivelyNotifications() {
        Object helper = sNotifyHelper;
        if (helper == null) return;
        for (Integer id : new java.util.ArrayList<Integer>(sNotifiedTaskIds)) {
            try {
                XposedHelpers.callMethod(helper, "cancelNotification", id.intValue());
            } catch (Throwable t) {
                XposedBridge.log(TAG + " cancel lively notif " + id + " failed: " + t.getMessage());
            }
        }
    }

    // ==================== 灵动窗口：设置页主题模式同步取色 ====================

    /**
     * 设置页主题三种模式（跟随系统 / 浅色 / 深色）同步到灵动窗口：
     * LivelyUi.isNight 是所有灵动取色的日夜判断入口；LivelyRes.res 返回的资源包
     * 负责解析日/夜颜色资源，这里把它的 Configuration.uiMode 同步成选定模式。
     */
    private void hookLivelyTheme(ClassLoader cl) {
        try {
            Class<?> ui = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyUi", cl);
            XposedHelpers.findAndHookMethod(ui, "isNight", Context.class, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        int mode = themeMode;
                        if (mode == THEME_LIGHT) param.setResult(Boolean.FALSE);
                        else if (mode == THEME_DARK) param.setResult(Boolean.TRUE);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " LivelyUi.isNight hook error: " + t.getMessage());
                    }
                }
            });
            XposedBridge.log(TAG + " LivelyUi.isNight theme hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook LivelyUi.isNight failed: " + t.getMessage());
        }

        try {
            Class<?> resCls = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyRes", cl);
            XposedHelpers.findAndHookMethod(resCls, "res", Context.class, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        Object rObj = param.getResult();
                        if (!(rObj instanceof Resources)) return;
                        Resources r = (Resources) rObj;
                        int mode = themeMode;
                        int wantUi;
                        if (mode == THEME_LIGHT) {
                            wantUi = Configuration.UI_MODE_NIGHT_NO;
                        } else if (mode == THEME_DARK) {
                            wantUi = Configuration.UI_MODE_NIGHT_YES;
                        } else {
                            Context c = param.args[0] instanceof Context
                                    ? (Context) param.args[0] : null;
                            if (c == null) return;
                            wantUi = c.getResources().getConfiguration().uiMode;
                        }
                        Configuration cur = r.getConfiguration();
                        int wantBits = wantUi & Configuration.UI_MODE_NIGHT_MASK;
                        if ((cur.uiMode & Configuration.UI_MODE_NIGHT_MASK) != wantBits) {
                            Configuration next = new Configuration(cur);
                            next.uiMode = (next.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                                    | wantBits;
                            r.updateConfiguration(next, r.getDisplayMetrics());
                        }
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " LivelyRes.res theme hook error: " + t.getMessage());
                    }
                }
            });
            XposedBridge.log(TAG + " LivelyRes.res theme hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook LivelyRes.res failed: " + t.getMessage());
        }
    }

    // ==================== 灵动窗口：清除改为清除应用进程 ====================

    /**
     * 坞窗底部的「清除」落在 {@code LivelyFloatHandleViewManager.clearAll()}：
     * 它先把 {@code getLivelyList()} 里的活跃窗口逐个退出到后台（官方口径是任务退后台后被冻结，
     * 进程还在），再 {@code FloatHandleController.removeAllFloatHandle()}。
     *
     * <p>这里在清除前先把这些应用的包名与 userId 存一份快照，等官方清完再逐个
     * {@code forceStopPackage}，效果等于「清除即杀进程」，而卡片删除仍由官方逻辑完成。</p>
     */
    private void hookClearToKillProcess(ClassLoader cl) {
        try {
            Class<?> managerClass = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", cl);
            XposedHelpers.findAndHookMethod(managerClass, "clearAll", new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    if (!clearKillProcess) return;
                    try {
                        sClearKillTargets.set(livelyPackages(cl));
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " 灵动坞OS clear kill: snapshot error " + t.getMessage());
                    }
                }

                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    List<Object[]> targets = sClearKillTargets.get();
                    sClearKillTargets.remove();
                    if (!clearKillProcess || targets == null || targets.isEmpty()) return;
                    for (Object[] target : targets) {
                        forceStopPackage((String) target[0], (Integer) target[1]);
                    }
                }
            });
            XposedBridge.log(TAG + " 灵动坞OS LivelyFloatHandleViewManager.clearAll hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook clearAll failed: " + t.getMessage());
        }
    }

    // ==================== 临时取证：动画入口调用栈 ====================

    /**
     * 只打日志、不改逻辑：hook {@code FloatHandleView.animateToNewMode(int, SwitchModeAnimCallback)}，
     * 记录每次动画的目标 mode 与调用栈，用来定位「坞窗展开后球被拉回半隐」的调用来源。
     */
    private void hookAnimTrace(ClassLoader cl) {
        try {
            Class<?> fhv = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.FloatHandleView", cl);
            Class<?> cb = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.SwitchModeAnimCallback", cl);
            XposedHelpers.findAndHookMethod(fhv, "animateToNewMode", int.class, cb, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    try {
                        Object a0 = param.args[0];
                        int toMode = a0 instanceof Integer ? (Integer) a0 : -999;
                        StackTraceElement[] st = new Throwable().getStackTrace();
                        StringBuilder sb = new StringBuilder();
                        sb.append("animTo=").append(toMode).append(" stack:");
                        int n = Math.min(st.length, 10);
                        for (int i = 1; i < n; i++) {
                            sb.append("\n    at ").append(st[i]);
                        }
                        XposedBridge.log(TAG + " LIVELY_TRACE " + sb);
                    } catch (Throwable ignored) {
                    }
                }
            });
            XposedBridge.log(TAG + " LIVELY_TRACE animateToNewMode hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook animateToNewMode failed: " + t.getMessage());
        }
    }

    /** 清除前快照：当前坞窗里每个应用的包名 + userId。 */
    private static List<Object[]> livelyPackages(ClassLoader cl) {
        List<Object[]> targets = new ArrayList<>();
        Class<?> controllerClass = XposedHelpers.findClass(
                "com.android.server.wm.FloatHandleController", cl);
        Object controller = XposedHelpers.callStaticMethod(controllerClass, "getInstance");
        if (controller == null) return targets;
        Object listObj = XposedHelpers.callMethod(controller, "getLivelyList");
        if (!(listObj instanceof List)) return targets;
        for (Object info : (List<?>) listObj) {
            if (info == null) continue;
            String pkg = null;
            try {
                pkg = (String) XposedHelpers.getObjectField(info, "packageName");
            } catch (Throwable ignored) {
            }
            if (pkg == null || pkg.isEmpty()) continue;
            int userId = 0;
            try {
                userId = XposedHelpers.getIntField(info, "userId");
            } catch (Throwable ignored) {
            }
            targets.add(new Object[]{pkg, Integer.valueOf(userId)});
        }
        return targets;
    }

    /** 与 freewindow 的 clearAllDockApps 同一口径：ActivityManager.getService().forceStopPackage。 */
    private static void forceStopPackage(String pkg, int userId) {
        try {
            Object am = XposedHelpers.callStaticMethod(android.app.ActivityManager.class, "getService");
            XposedHelpers.callMethod(am, "forceStopPackage", pkg, userId);
            XposedBridge.log(TAG + " 灵动坞OS clear kill: force stopped " + pkg + " userId=" + userId);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " clear kill forceStop error(" + pkg + "): " + t.getMessage());
        }
    }

    // ==================== 灵动窗口：首次拖动直达坞窗 ====================

    /**
     * 官方拖动收起的去向由 {@code LivelyDefaultStatePolicy.needDefaultRun(int)} 决定：
     * 只有 taskId 已经进过坞窗（被 onLivelyChanged 记进 mLivelyList）才返回 true，
     * 所以第一次拖动总是走普通最小化。这里让它恒为 true，
     * 外层 {@code isLivelySupportAndEnable()} 仍由官方判断，坞窗没开时不受影响。
     */
    private void hookFirstDragToDock(ClassLoader cl) {
        try {
            Class<?> policyClass = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyDefaultStatePolicy", cl);
            XposedHelpers.findAndHookMethod(policyClass, "needDefaultRun", int.class,
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            if (!firstDragToDock) return;
                            try {
                                int taskId = (int) (Integer) param.args[0];
                                param.setResult(Boolean.TRUE);
                                XposedBridge.log(TAG + " 灵动坞OS needDefaultRun forced true taskId=" + taskId);
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " needDefaultRun hook error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " 灵动坞OS LivelyDefaultStatePolicy.needDefaultRun hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook needDefaultRun failed: " + t.getMessage());
        }
        // C17（ColorOS）自由小窗底条拖到屏幕边缘收起时不查 needDefaultRun：
        // FlexibleTaskScaleManager.startGestureLeftOrRight 直接 new ExitFlexibleTaskToFloatStrategy，
        // mNeedRun 保持默认 false → FloatHandleInfo.type=0（普通最小化浮标）。
        // 该路径独有 setStartBounds 调用，在它之后把 mNeedRun 置 true 即直达灵动窗口。
        try {
            Class<?> strategyClass = XposedHelpers.findClass(
                    "com.android.server.wm.ExitFlexibleTaskToFloatStrategy", cl);
            XposedHelpers.findAndHookMethod(strategyClass, "setStartBounds", Rect.class,
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            if (!firstDragToDock) return;
                            try {
                                XposedHelpers.callMethod(param.thisObject, "setNeedRun", Boolean.TRUE);
                                int taskId = -1;
                                try {
                                    Object task = XposedHelpers.getObjectField(param.thisObject, "mTask");
                                    if (task != null) taskId = XposedHelpers.getIntField(task, "mTaskId");
                                } catch (Throwable ignored) {
                                }
                                XposedBridge.log(TAG + " 灵动坞OS dragToFloat forced needRun taskId=" + taskId);
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " dragToFloat hook error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " 灵动坞OS ExitFlexibleTaskToFloatStrategy.setStartBounds hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook setStartBounds failed: " + t.getMessage());
        }
    }

    // ==================== 灵动窗口：解除包名 / 场景不支持限制 ====================

    /**
     * 参考 LivelyRunHook 的 hookConfigGuards + hookLivelyLimits：
     * OplusLivelyFloatConfigHelper 的 isUnLivelyPackage / isUnLivelyWithActivity /
     * isUnLivelyWithComponentName 置 false（解除包名、Activity、组件维度的黑名单），
     * getLivelyEnable 置 true；FloatHandleController 的 isSupporLivelyWithToast /
     * isSupporLively 置 true（不再弹 "not support mini run"，也不再因场景不支持被拦下）。
     * 开关关着时一律不碰，走官方原逻辑。
     */
    private void hookUnsupportScene(ClassLoader cl) {
        try {
            Class<?> configClass = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper", cl);
            hookBooleanResult(configClass, "isUnLivelyPackage", false);
            hookBooleanResult(configClass, "isUnLivelyWithActivity", false);
            hookBooleanResult(configClass, "isUnLivelyWithComponentName", false);
            hookBooleanResult(configClass, "getLivelyEnable", true);
            XposedBridge.log(TAG + " 灵动坞OS OplusLivelyFloatConfigHelper unsupport guards hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook OplusLivelyFloatConfigHelper failed: " + t.getMessage());
        }
        try {
            Class<?> controllerClass = XposedHelpers.findClass(
                    "com.android.server.wm.FloatHandleController", cl);
            hookBooleanResult(controllerClass, "isSupporLivelyWithToast", true);
            hookBooleanResult(controllerClass, "isSupporLively", true);
            XposedBridge.log(TAG + " 灵动坞OS FloatHandleController lively support hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook FloatHandleController lively support failed: " + t.getMessage());
        }
    }

    /** 把类里所有同名 boolean 返回方法在开关打开时改写为固定值；官方原值本来就一致时不打日志。 */
    private void hookBooleanResult(Class<?> clazz, final String methodName, final boolean value) {
        for (final Method method : clazz.getDeclaredMethods()) {
            if (!methodName.equals(method.getName())) continue;
            Class<?> ret = method.getReturnType();
            if (ret != boolean.class && ret != Boolean.class) continue;
            if (java.lang.reflect.Modifier.isAbstract(method.getModifiers())
                    || java.lang.reflect.Modifier.isNative(method.getModifiers())) continue;
            try {
                method.setAccessible(true);
                XposedBridge.hookMethod(method, new XC_MethodHook() {
                    @Override
                    protected void afterHookedMethod(MethodHookParam param) {
                        if (!unsupportScene) return;
                        Object before = param.getResult();
                        if (before instanceof Boolean && ((Boolean) before).booleanValue() == value) return;
                        param.setResult(Boolean.valueOf(value));
                        XposedBridge.log(TAG + " unsupport scene override " + methodName
                                + " " + before + " -> " + value);
                    }
                });
            } catch (Throwable t) {
                XposedBridge.log(TAG + " hook " + clazz.getSimpleName() + "." + methodName
                        + " failed: " + t.getMessage());
            }
        }
    }

    // ==================== 灵动窗口：后台运行时长 ====================

    /**
     * 官方「后台运行 1 小时」的判点在
     * {@code LivelyFloatHandleViewManager$TimeOutPolicy} 里的那个无参 lambda
     * （{@code lambda$new$0}，原 {@code checkTimeout}）：遍历 {@code mRunningInfos}，
     * {@code now - mStartTime >= SystemProperties.getLong("debug.livelytimeout", 3600000L)}
     * 就 {@code exitLively(taskId)}。
     *
     * <p>这里不改方法体，而是接管这一次判定：用同一张表、同一个 Handler、同一个
     * {@code mCheckTimeout} Runnable，按用户选的时长重新算，算完把原方法整段跳过。
     * 当选「1 小时（官方默认）」时完全不碰，走官方原逻辑。</p>
     */
    private void hookLivelyTimeout(ClassLoader cl) {
        try {
            Class<?> policyClass = XposedHelpers.findClass(
                    "com.android.server.wm.floathandle.LivelyFloatHandleViewManager$TimeOutPolicy", cl);
            Method check = findTimeoutCheck(policyClass);
            if (check == null) {
                XposedBridge.log(TAG + " lively timeout: check method not found");
                return;
            }
            XposedBridge.hookMethod(check, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    if (livelyHours == 1) return;
                    try {
                        if (recalcLivelyTimeout(param.thisObject)) {
                            param.setResult(null);
                        }
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " lively timeout hook error: " + t.getMessage());
                    }
                }
            });
            XposedBridge.log(TAG + " 灵动坞OS LivelyFloatHandleViewManager.TimeOutPolicy hook success: "
                    + check.getName() + " hours=" + livelyHours);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook lively timeout failed: " + t.getMessage());
        }
    }

    /** TimeOutPolicy 里那个无参 void 的超时判定方法（真名 lambda$new$0，备用名判定避开 refresh）。 */
    private static Method findTimeoutCheck(Class<?> policyClass) {
        Method fallback = null;
        for (Method m : policyClass.getDeclaredMethods()) {
            if (m.getParameterCount() != 0 || m.getReturnType() != void.class) continue;
            if (m.getName().startsWith("lambda$new")) {
                m.setAccessible(true);
                return m;
            }
            if (!"refresh".equals(m.getName()) && fallback == null) fallback = m;
        }
        if (fallback != null) fallback.setAccessible(true);
        return fallback;
    }

    /**
     * 按用户选的时长重算一遍。返回 true 表示已经处理完、让原方法跳过。
     *
     * <p>时长 0 = 不限：把在跑的检查撤掉，永不退出（不额外排期，不引入任何自建定时）。</p>
     */
    private boolean recalcLivelyTimeout(Object policy) {
        Object manager = XposedHelpers.getObjectField(policy, "this$0");
        Object mapObj = XposedHelpers.getObjectField(policy, "mRunningInfos");
        if (manager == null || !(mapObj instanceof Map)) return false;
        Map<?, ?> running = (Map<?, ?>) mapObj;

        Handler handler = (Handler) XposedHelpers.getObjectField(manager, "mHandler");
        Runnable check = (Runnable) XposedHelpers.getObjectField(policy, "mCheckTimeout");
        if (handler == null || check == null) return false;

        long cfgMs = livelyHours <= 0 ? 0 : livelyHours * 3600000L;
        long now = System.currentTimeMillis();
        long delay = -1;
        boolean fieldOk = true;

        Iterator<? extends Map.Entry<?, ?>> it = running.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<?, ?> entry = it.next();
            Object info = entry.getValue();
            if (info == null) continue;
            long start = startTimeOf(info);
            if (start < 0) {
                fieldOk = false;
                break;
            }
            long elapsed = now - start;
            if (cfgMs > 0 && elapsed >= cfgMs) {
                it.remove();
                int taskId = taskIdOf(info);
                XposedBridge.log(TAG + " 灵动坞OS lively run timeout(" + livelyHours
                        + "h) exit taskId=" + taskId);
                exitLively(manager, taskId);
                continue;
            }
            if (cfgMs > 0) {
                long wait = cfgMs - elapsed;
                if (delay < 0 || wait < delay) delay = wait;
            }
        }
        if (!fieldOk) return false;

        handler.removeCallbacks(check);
        if (cfgMs > 0 && delay > 0) {
            handler.postDelayed(check, delay);
        }
        return true;
    }

    private static void exitLively(Object manager, int taskId) {
        try {
            Class<?> controllerClass = XposedHelpers.findClass(
                    "com.android.server.wm.FloatHandleController", manager.getClass().getClassLoader());
            Object controller = XposedHelpers.callStaticMethod(controllerClass, "getInstance");
            if (controller != null) {
                XposedHelpers.callMethod(controller, "exitLively", taskId);
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " exitLively failed: " + t.getMessage());
        }
    }

    private static volatile Field sStartTimeField;
    private static volatile boolean sStartTimeFieldResolved;

    /** FloatTimeInfo 里的开始时间（long）。读不到返回 -1，上层就交回官方逻辑。 */
    private static long startTimeOf(Object info) {
        Field field = sStartTimeField;
        if (!sStartTimeFieldResolved) {
            Class<?> clazz = info.getClass();
            try {
                field = XposedHelpers.findField(clazz, "mStartTime");
            } catch (Throwable ignored) {
                field = null;
            }
            if (field == null) {
                for (Field candidate : clazz.getDeclaredFields()) {
                    if (candidate.getType() == long.class) {
                        field = candidate;
                        break;
                    }
                }
            }
            if (field != null) {
                try {
                    field.setAccessible(true);
                } catch (Throwable ignored) {
                }
            }
            sStartTimeField = field;
            sStartTimeFieldResolved = true;
        }
        if (field == null) return -1;
        try {
            return field.getLong(info);
        } catch (Throwable t) {
            return -1;
        }
    }

    private static int taskIdOf(Object info) {
        try {
            return XposedHelpers.getIntField(info, "mTaskId");
        } catch (Throwable ignored) {
            try {
                return XposedHelpers.getIntField(info, "taskId");
            } catch (Throwable ignored2) {
                return -1;
            }
        }
    }

    // ==================== 灵动窗口：后台运行数量 ====================

    /**
     * 官方「最多支持 2 个应用后台运行」落在
     * {@code FloatHandleController.checkLivelySizeMaybeChangeToStatic(boolean)}：
     * {@code if (getLivelySize() == 2)} 就把列表里第二个降级成静态。
     *
     * <p>这里把阈值挪到 {@link #LIVELY_COUNT_LIMIT}：12 个以内一律跳过官方这段，
     * 到 12 个时由我们按同样的方式降级一个，其余行为（列表顺序、静态数清理）都不变。</p>
     */
    private void hookLivelyCount(ClassLoader cl) {
        try {
            Class<?> controllerClass = XposedHelpers.findClass(
                    "com.android.server.wm.FloatHandleController", cl);
            XposedHelpers.findAndHookMethod(controllerClass, "checkLivelySizeMaybeChangeToStatic",
                    boolean.class, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            if (!livelyUnlockCount) return;
                            try {
                                Object controller = param.thisObject;
                                int size = (Integer) XposedHelpers.callMethod(controller, "getLivelySize");
                                if (size < LIVELY_COUNT_LIMIT) {
                                    // 官方只会对 size == 2 动手，12 以内直接不让它介入
                                    param.setResult(null);
                                    return;
                                }
                                Object listObj = XposedHelpers.getObjectField(
                                        controller, "mFloatHandleInfoList");
                                if (!(listObj instanceof List)) return;
                                List<?> list = (List<?>) listObj;
                                if (list.size() < 2) return;
                                Object victim = list.get(1);
                                boolean pendingAdd = (Boolean) param.args[0];
                                XposedHelpers.callMethod(controller, "changeToStatic", victim, pendingAdd);
                                param.setResult(null);
                                XposedBridge.log(TAG + " 灵动坞OS lively count limit " + LIVELY_COUNT_LIMIT
                                        + " reached, demote taskId=" + taskIdOf(victim));
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " lively count hook error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " 灵动坞OS FloatHandleController.lively count limit -> "
                    + LIVELY_COUNT_LIMIT);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook lively count failed: " + t.getMessage());
        }
    }

    /**
     * 官方 {@code loadResource()} 是 {@code mLimitMaxFloatNum = LIMIT_FLOAT_NUM}
     * （灵动支持时 12）；移植版这行写死成 2，{@code handleExceedLimitFlexibleTask}
     * 到第 3 个就把后续的降级成静态，表现为「只能放 2 个」。
     * 这里按官方口径在 getter 兜回来，不动 dex 字节码。
     */
    private void hookLimitMaxFloatNum(ClassLoader cl) {
        try {
            Class<?> controllerClass = XposedHelpers.findClass(
                    "com.android.server.wm.FloatHandleController", cl);
            // dex 里 LIMIT_FLOAT_NUM 是字段默认值 2（移植时没照官方改成 lively?12:2），
            // 读它只会拿回 2，所以这里直接用模块的 12 作为官方口径的灵动上限。
            final int limit = LIVELY_COUNT_LIMIT;
            XposedHelpers.findAndHookMethod(controllerClass, "getLimitMaxFloatNum",
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            if (!livelyUnlockCount) return;
                            Object cur = param.getResult();
                            if (cur instanceof Integer && ((Integer) cur) < limit) {
                                param.setResult(limit);
                            }
                        }
                    });
            XposedBridge.log(TAG + " 灵动坞OS getLimitMaxFloatNum -> " + limit);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook limit max float failed: " + t.getMessage());
        }
    }

    /**
     * 新窗口进坞窗时官方还有第二处硬编码，光改上面那个方法不够：
     * {@code FloatHandleController.updateInfoMapForAdd()} 里
     * {@code if (livelySize == 2) changeToStatic(mFloatHandleInfoList.get(livelySize - 1), true)}，
     * 也就是后台运行已有 2 个时，新来的那个会把前一个踢成静态。
     *
     * <p>这里按调用来源把这次降级拦掉（只有从 updateInfoMapForAdd 调进来的改动），
     * 12 个满员时反过来把新窗口本身按静态加入，保证总数不超。</p>
     */
    private void hookJoinLivelyGuard(ClassLoader cl) {
        try {
            Class<?> controllerClass = XposedHelpers.findClass(
                    "com.android.server.wm.FloatHandleController", cl);

            // 参数类型是 floathandle 里的 FloatHandleInfo，直接按类名取容易因包名变化失败，
            // 这里按方法名 + 参数个数从控制器里捞，不依赖外部类名。
            for (Method method : controllerClass.getDeclaredMethods()) {
                if (!"updateInfoMapForAdd".equals(method.getName())) continue;
                if (method.getParameterCount() != 1) continue;
                method.setAccessible(true);
                XposedBridge.hookMethod(method, new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!livelyUnlockCount) return;
                        try {
                            Object info = param.args[0];
                            if (info == null) return;
                            if (XposedHelpers.getIntField(info, "type") != 1) return;
                            int lively = (Integer) XposedHelpers.callMethod(
                                    param.thisObject, "getLivelySize");
                            if (lively < LIVELY_COUNT_LIMIT) return;
                            XposedHelpers.setIntField(info, "type", 0);
                            XposedBridge.log(TAG + " 灵动坞OS lively full(" + LIVELY_COUNT_LIMIT
                                    + "), add new window as static taskId=" + taskIdOf(info));
                        } catch (Throwable t) {
                            XposedBridge.log(TAG + " updateInfoMapForAdd guard error: " + t.getMessage());
                        }
                    }
                });
            }

            for (Method method : controllerClass.getDeclaredMethods()) {
                if (!"changeToStatic".equals(method.getName())) continue;
                if (method.getReturnType() != int.class || method.getParameterCount() != 2) continue;
                method.setAccessible(true);
                XposedBridge.hookMethod(method, new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!livelyUnlockCount) return;
                        try {
                            if (!calledFrom("updateInfoMapForAdd")) return;
                            Object controller = param.thisObject;
                            int lively = (Integer) XposedHelpers.callMethod(controller, "getLivelySize");
                            if (lively >= LIVELY_COUNT_LIMIT) return;
                            param.setResult(0);
                            XposedBridge.log(TAG + " 灵动坞OS skip updateInfoMap lively demote, lively="
                                    + lively);
                        } catch (Throwable t) {
                            XposedBridge.log(TAG + " changeToStatic guard error: " + t.getMessage());
                        }
                    }
                });
            }
            XposedBridge.log(TAG + " 灵动坞OS updateInfoMapForAdd lively demote guard installed");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook updateInfoMap guard failed: " + t.getMessage());
        }
    }

    /** 当前调用栈里是否出现过指定方法名（用来区分 changeToStatic 的调用来源）。 */
    private static boolean calledFrom(String... methodNames) {
        for (StackTraceElement e : Thread.currentThread().getStackTrace()) {
            String name = e.getMethodName();
            for (String target : methodNames) {
                if (target.equals(name)) return true;
            }
        }
        return false;
    }

    // ==================== 标题栏装饰 ====================

    private void hookTouchThroughCarve(Class<?> captionViewClass) {
        try {
            Class<?> baseClass = XposedHelpers.findClass(
                    "com.android.server.wm.FlexibleCaptionView", captionViewClass.getClassLoader());

            XposedHelpers.findAndHookMethod(baseClass, "updateTouchableRegion", Region.class,
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            try {
                                if (!hideThreeDot) return;

                                // ColorOS 16：mThreeButtonFrame / mHandleButtonRegion 铺满整个 caption，挖任何一块都会拖不动。
                                if (isColorOs16Rom()) {
                                    XposedBridge.log(TAG + " skip carve on coloros16 rom: " + romDisplayId());
                                    return;
                                }

                                // 迷你浮窗：整块矩形要靠它接手势与「单击恢复小窗」，只在普通小窗态穿透。
                                if (isMiniZoomState(param.thisObject)) {
                                    XposedBridge.log(TAG + " skip carve in mini state");
                                    return;
                                }

                                Region region = (Region) param.args[0];
                                if (region == null || region.isEmpty()) return;

                                Rect hot = handleButtonRegion(param.thisObject);
                                if (hot == null || hot.isEmpty()) return;

                                if (isRegionTooLarge(param.thisObject, hot)) {
                                    XposedBridge.log(TAG + " skip carve: three-dot hot region too large "
                                            + hot.toShortString());
                                    return;
                                }

                                // 在副本上挖，且挖完必须还剩得下一块像样的触摸区；空 Region 等价「整窗可触摸」。
                                Region carved = new Region(region);
                                carved.op(hot, Region.Op.DIFFERENCE);
                                if (carved.isEmpty()) {
                                    XposedBridge.log(TAG + " skip carve: region would become empty");
                                    return;
                                }
                                param.args[0] = carved;
                                XposedBridge.log(TAG + " carved three-dot touch region for touch-through: "
                                        + hot.toShortString() + " remain=" + carved.getBounds().toShortString());
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " updateTouchableRegion carve error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " touch-through carve hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook updateTouchableRegion failed: " + t.getMessage());
        }
    }

    /** 迷你（含 ready）态：该状态下标题栏要独占整块区域做手势与单点恢复。 */
    private static boolean isMiniZoomState(Object captionView) {
        if (!(captionView instanceof View)) return false;
        try {
            Object v = XposedHelpers.callMethod(captionView, "isMiniZoomState");
            return v instanceof Boolean && (Boolean) v;
        } catch (Throwable ignored) {
            return false;
        }
    }

    /** 系统真正的三点按钮热区（caption 局部坐标），挖空以它为准。 */
    private static Rect handleButtonRegion(Object captionView) {
        try {
            Object mgr = XposedHelpers.getObjectField(captionView, "mFlexibleCaptionViewRegionMgr");
            if (mgr == null) return null;
            Object r = XposedHelpers.getObjectField(mgr, "mHandleButtonRegion");
            return (r instanceof Rect) ? new Rect((Rect) r) : null;
        } catch (Throwable ignored) {
            return null;
        }
    }

    /** 设备 rom 版本串：PLK110_16.0.0.211(CN01)、RMX5200_17.0.0.xxx、RMX3820_16.0.3.501。 */
    private static String sRomDisplayId;

    private static String romDisplayId() {
        if (sRomDisplayId != null) return sRomDisplayId;
        try {
            Class<?> sp = Class.forName("android.os.SystemProperties");
            Object v = sp.getMethod("get", String.class).invoke(null, "ro.build.display.id");
            sRomDisplayId = (v instanceof String) ? (String) v : "";
        } catch (Throwable t) {
            sRomDisplayId = "";
        }
        return sRomDisplayId;
    }

    /** realme 机型（RMX 前缀）一律不算 ColorOS 16；其余取 _ 后第一段版本号，16. 开头即 ColorOS 16。 */
    private static boolean isColorOs16Rom() {
        String id = romDisplayId();
        if (id.isEmpty()) return false;
        int us = id.indexOf('_');
        if (us < 0 || us + 3 > id.length()) return false;
        String model = id.substring(0, us);
        if (model.startsWith("RMX")) return false;
        String ver = id.substring(us + 1);
        return ver.startsWith("16.");
    }

    /** 触摸矩形是否大得不像「三点按钮热区」（面积 ≥ caption 的 40%）。 */
    private static boolean isRegionTooLarge(Object captionView, Rect rect) {
        if (!(captionView instanceof View) || rect == null) return true;
        View v = (View) captionView;
        int w = v.getWidth();
        int h = v.getHeight();
        if (w <= 0 || h <= 0) return true;
        long all = (long) w * h;
        long area = (long) rect.width() * rect.height();
        return area * 10 >= all * 4;
    }

    /**
     * 拦截 FlexibleCaptionView.onSingleTapUp(MotionEvent)：
     * 当 actionFlag == HANDLE_EVENT(1) 且触摸点位于三点按钮触摸区域时，直接返回 false，阻止弹出菜单。
     */
    private void hookSingleTapUpMenuBlock(Class<?> captionViewClass) {
        try {
            Class<?> baseClass = XposedHelpers.findClass(
                    "com.android.server.wm.FlexibleCaptionView", captionViewClass.getClassLoader());

            XposedHelpers.findAndHookMethod(baseClass, "onSingleTapUp", MotionEvent.class,
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            try {
                                if (!hideThreeDot) return;

                                Object thisObj = param.thisObject;

                                // 迷你浮窗的单击是「恢复成自由小窗」，吞掉会把恢复打死。
                                if (isMiniZoomState(thisObj)) return;

                                Rect region = handleButtonRegion(thisObj);
                                if (region == null || region.isEmpty()) return;

                                MotionEvent ev = (MotionEvent) param.args[0];
                                int x = (int) ev.getX();
                                int y = (int) ev.getY();
                                if (!region.contains(x, y)) return;

                                int actionFlag = (int) XposedHelpers.getIntField(thisObj, "mActionFlag");

                                // ColorOS 16：mActionFlag 有时来不及在 UP 前更新为 1，改纯坐标判定；
                                // 若该 ROM 把矩形放大到接近整个 caption，则退回 flag 判定，避免误吞其他按钮。
                                if (isColorOs16Rom() && !isRegionTooLarge(thisObj, region)) {
                                    XposedBridge.log(TAG + " blocked three-dot menu tap (c16, by rect) at "
                                            + x + "," + y);
                                    param.setResult(false);
                                    return;
                                }

                                if (actionFlag != 1) return;

                                XposedBridge.log(TAG + " blocked three-dot menu tap at " + x + "," + y);
                                param.setResult(false);
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " onSingleTapUp block error: " + t.getMessage());
                            }
                        }
                    });
            XposedBridge.log(TAG + " FlexibleCaptionView.onSingleTapUp menu block hook success");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook onSingleTapUp failed: " + t.getMessage());
        }
    }

    /**
     * 移除顶部“三点菜单按钮”（自由小窗的“浮窗控制器”）。
     * 主路径按资源名精确移除 flexible_simple_mode，退化到 control_flexible，再退化到语义/启发式查找。
     */
    private View removeThreeDotMenuButton(View root) {
        if (root == null) return null;

        View simpleMode = findViewByResName(root, "flexible_simple_mode");
        if (simpleMode != null) {
            removeViewCleanly(simpleMode);
            return simpleMode;
        }
        View control = findViewByResName(root, "control_flexible");
        if (control != null) {
            removeViewCleanly(control);
            return control;
        }

        View semantic = findMenuButtonBySemantics(root);
        if (semantic != null) {
            removeViewCleanly(semantic);
            return semantic;
        }
        if (root instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) root;
            for (int i = 0; i < group.getChildCount(); i++) {
                View child = group.getChildAt(i);
                if (isLikelyMenuButton(child)) {
                    removeViewCleanly(child);
                    return child;
                }
            }
        }
        return null;
    }

    /** 按资源名（如 "oplus:id/flexible_simple_mode"）在视图树中递归查找视图。 */
    private View findViewByResName(View view, String simpleResName) {
        if (view == null) return null;
        try {
            int id = view.getId();
            if (id != View.NO_ID) {
                String resName = view.getResources().getResourceName(id);
                if (resName != null && resName.endsWith("/" + simpleResName)) {
                    return view;
                }
            }
        } catch (Throwable ignored) {
        }
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                View hit = findViewByResName(group.getChildAt(i), simpleResName);
                if (hit != null) return hit;
            }
        }
        return null;
    }

    private View findMenuButtonBySemantics(View view) {
        if (view == null) return null;

        if (isSemanticMenuButton(view)) return view;

        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                View hit = findMenuButtonBySemantics(group.getChildAt(i));
                if (hit != null) return hit;
            }
        }
        return null;
    }

    /** 通过 id 资源名 / contentDescription 判断是否是“更多/菜单”按钮。 */
    private boolean isSemanticMenuButton(View v) {
        if (isHandleView(v)) return false;

        try {
            int id = v.getId();
            if (id != View.NO_ID) {
                String resName = v.getResources().getResourceName(id).toLowerCase();
                if (resName.contains("menu") || resName.contains("more")
                        || resName.contains("overflow")) {
                    if (isButtonLike(v)) return true;
                }
            }
        } catch (Throwable ignored) {
        }
        CharSequence cd = v.getContentDescription();
        if (cd != null) {
            String s = cd.toString().toLowerCase();
            if (s.contains("更多") || s.contains("菜单") || s.contains("menu") || s.contains("more")
                    || s.contains("overflow")) {
                if (isButtonLike(v)) return true;
            }
        }
        return false;
    }

    /** 判断视图是否是“把手”类（底部横条/把手），这些不是三点菜单按钮。 */
    private boolean isHandleView(View v) {
        try {
            int id = v.getId();
            if (id != View.NO_ID) {
                String resName = v.getResources().getResourceName(id).toLowerCase();
                if (resName.contains("handle")) return true;
            }
        } catch (Throwable ignored) {
        }
        CharSequence cd = v.getContentDescription();
        if (cd != null) {
            String s = cd.toString();
            if (s.contains("把手") || s.contains("handle")) return true;
        }
        return false;
    }

    /** 判断是否像按钮（可点击或为 ImageView/ImageButton 等控件型）。 */
    private boolean isButtonLike(View v) {
        return v.isClickable() || v instanceof ImageView
                || v.getClass().getSimpleName().toLowerCase().contains("imagebutton")
                || v.getClass().getSimpleName().toLowerCase().contains("button");
    }

    /** 兜底启发式：只在语义定位失败时使用，做了保守过滤，避免误删关闭/最小化按钮。 */
    private boolean isLikelyMenuButton(View v) {
        if (v == null || !isButtonLike(v)) return false;
        if (isHandleView(v)) return false;
        try {
            int id = v.getId();
            if (id != View.NO_ID) {
                String resName = v.getResources().getResourceName(id).toLowerCase();
                if (resName.contains("close") || resName.contains("minimize")
                        || resName.contains("maximize") || resName.contains("back")) {
                    return false;
                }
            }
        } catch (Throwable ignored) {
        }
        return true;
    }

    /** 从父容器中干净移除视图（真正删掉而非隐藏），并把 parent/index 记下来以便按开关恢复。 */
    private void removeViewCleanly(View v) {
        if (v == null) return;
        ViewGroup parent = (v.getParent() instanceof ViewGroup) ? (ViewGroup) v.getParent() : null;
        if (parent != null) {
            int index = parent.indexOfChild(v);
            try {
                parent.removeView(v);
                sPendingRemovedChild = new RemovedCaptionChild(parent, v, index);
                return;
            } catch (Throwable ignored) {
            }
        }
        v.setVisibility(View.GONE);
    }

    /** 被摘下的三点按钮：记着原来的父容器和位置，关掉开关时按原样插回去。 */
    private static final class RemovedCaptionChild {
        private final java.lang.ref.WeakReference<ViewGroup> parent;
        private final java.lang.ref.WeakReference<View> child;
        private final int index;

        RemovedCaptionChild(ViewGroup parent, View child, int index) {
            this.parent = new java.lang.ref.WeakReference<>(parent);
            this.child = new java.lang.ref.WeakReference<>(child);
            this.index = index;
        }

        boolean restore() {
            ViewGroup p = parent.get();
            View c = child.get();
            if (p == null || c == null) return false;
            if (c.getParent() != null) return true;
            try {
                p.addView(c, Math.min(index, p.getChildCount()));
                return true;
            } catch (Throwable t) {
                XposedBridge.log(TAG + " restore three-dot button failed: " + t.getMessage());
                return false;
            }
        }
    }

    /** 把当前开关应用到某个标题栏实例；必须在它所属的 UI 线程上执行。 */
    private void applyCaptionPolicy(Object captionObj) {
        if (!(captionObj instanceof View)) return;
        View root = (View) captionObj;

        if (hideBottomBar) {
            try {
                View bottomFrame = (View) XposedHelpers.getObjectField(captionObj, "mBottomFrame");
                View bottomHandleView = (View) XposedHelpers.getObjectField(captionObj, "mBottomHandleView");
                View bottomHandleLongView = (View) XposedHelpers.getObjectField(captionObj, "mBottomHandleLongView");
                if (bottomFrame != null) bottomFrame.setVisibility(View.INVISIBLE);
                if (bottomHandleView != null) bottomHandleView.setVisibility(View.INVISIBLE);
                if (bottomHandleLongView != null) bottomHandleLongView.setVisibility(View.INVISIBLE);
                XposedBridge.log(TAG + " hidden freeform bottom handle bar");
            } catch (Throwable t) {
                XposedBridge.log(TAG + " hide bottom bar failed: " + t.getMessage());
            }
        }

        if (hideThreeDot) {
            if (sRemovedCaptionChildren.containsKey(root)) return;
            if (DUMP_CAPTION_TREE) {
                dumpViewTree(root, 0);
            }
            sPendingRemovedChild = null;
            View menuButton = removeThreeDotMenuButton(root);
            if (menuButton != null) {
                RemovedCaptionChild removed = sPendingRemovedChild;
                if (removed != null) sRemovedCaptionChildren.put(root, removed);
                XposedBridge.log(TAG + " removed freeform three-dot menu button: " + describe(menuButton));
            } else {
                XposedBridge.log(TAG + " three-dot menu button not found (try DUMP_CAPTION_TREE=true to locate its id)");
            }
        } else {
            RemovedCaptionChild removed = sRemovedCaptionChildren.remove(root);
            if (removed != null && removed.restore()) {
                XposedBridge.log(TAG + " restored freeform three-dot menu button");
            }
        }
    }

    /** 登记标题栏实例，开关变化时可被就地刷新（弱引用，不拖住窗口）。 */
    private static void trackCaptionView(View v) {
        if (v == null) return;
        synchronized (sCaptionViews) {
            java.util.Iterator<java.lang.ref.WeakReference<View>> it = sCaptionViews.iterator();
            while (it.hasNext()) {
                View alive = it.next().get();
                if (alive == null) {
                    it.remove();
                    continue;
                }
                if (alive == v) return;
            }
            sCaptionViews.add(new java.lang.ref.WeakReference<>(v));
        }
    }

    /** 开关变化后刷新所有已存在的标题栏：抛到各自的 UI 线程执行，避免跨线程碰 View。 */
    private static void refreshCaptionPolicies() {
        final FreeWindowHook hook = sInstance;
        if (hook == null) return;
        final List<View> aliveViews = new ArrayList<>();
        synchronized (sCaptionViews) {
            java.util.Iterator<java.lang.ref.WeakReference<View>> it = sCaptionViews.iterator();
            while (it.hasNext()) {
                View v = it.next().get();
                if (v == null) {
                    it.remove();
                    continue;
                }
                aliveViews.add(v);
            }
        }
        for (final View v : aliveViews) {
            v.post(new Runnable() {
                @Override
                public void run() {
                    try {
                        hook.applyCaptionPolicy(v);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " refresh caption failed: " + t.getMessage());
                    }
                }
            });
        }
    }

    /** 生成便于阅读的视图描述，用于日志。 */
    private String describe(View v) {
        StringBuilder sb = new StringBuilder(v.getClass().getSimpleName());
        sb.append('@').append(Integer.toHexString(v.hashCode()));
        try {
            int id = v.getId();
            if (id != View.NO_ID) {
                sb.append(" id=").append(v.getResources().getResourceName(id));
            }
        } catch (Throwable ignored) {
        }
        CharSequence cd = v.getContentDescription();
        if (cd != null && cd.length() > 0) sb.append(" desc=").append(cd);
        return sb.toString();
    }

    /** 打印标题栏视图树（用于在真机上确认三点按钮 id）。 */
    private void dumpViewTree(View v, int depth) {
        if (v == null) return;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < depth; i++) sb.append("  ");
        sb.append(describe(v));
        XposedBridge.log(TAG + " tree: " + sb);
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) dumpViewTree(g.getChildAt(i), depth + 1);
        }
    }
}
