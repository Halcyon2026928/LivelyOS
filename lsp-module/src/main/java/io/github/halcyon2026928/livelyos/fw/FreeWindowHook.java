package io.github.halcyon2026928.livelyos.fw;

import android.content.Context;
import android.database.Cursor;
import android.graphics.Rect;
import android.graphics.Region;
import android.os.Handler;
import android.os.Looper;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;

import java.util.ArrayList;
import java.util.List;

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

    /** 设为 true 时会把 FlexibleTaskCaptionView 的完整视图树打印到 Xposed 日志，便于在真机上确认三点按钮的确切 id。 */
    private static final boolean DUMP_CAPTION_TREE = false;

    private boolean hideBottomBar = true;
    private boolean hideThreeDot = true;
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
            }
        }
        configLoaded = true;
        bootstrapStoreOnce();
        XposedBridge.log(TAG + " config(provider async) -> hideBottomBar=" + hideBottomBar
                + " hideThreeDot=" + hideThreeDot);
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
            hideBottomBar = prefs.getBoolean(KEY_HIDE_BOTTOM_BAR, true);
            hideThreeDot = prefs.getBoolean(KEY_HIDE_THREE_DOT, true);
            configLoaded = true;
            bootstrapStoreOnce();
            XposedBridge.log(TAG + " config(xprefs readable=" + prefs.getFile().canRead()
                    + ") -> hideBottomBar=" + hideBottomBar
                    + " hideThreeDot=" + hideThreeDot);
        } catch (Throwable t) {
            XposedBridge.log(TAG + " XSharedPreferences error: " + t.getMessage());
        }
    }

    /** 应用 system_server 落盘里的那份设置。开机 restore 和 app 每次推送都走这里，两处口径必须一致。 */
    void applyConfigFromStore(java.util.Map<String, String> map) {
        if (map == null || map.isEmpty()) return;
        hideBottomBar = boolOf(map, KEY_HIDE_BOTTOM_BAR, hideBottomBar);
        hideThreeDot = boolOf(map, KEY_HIDE_THREE_DOT, hideThreeDot);
        configLoaded = true;
        XposedBridge.log(TAG + " config(store) -> hideBottomBar=" + hideBottomBar
                + " hideThreeDot=" + hideThreeDot);
        // 推送到新值后立刻刷已存在的标题栏，不必等用户重开窗口。
        refreshCaptionPolicies();
    }

    /** 当前开关快照，交给 SettingsStore 落盘用。 */
    java.util.Map<String, String> configToMap() {
        java.util.Map<String, String> map = new java.util.LinkedHashMap<>();
        map.put(KEY_HIDE_BOTTOM_BAR, String.valueOf(hideBottomBar));
        map.put(KEY_HIDE_THREE_DOT, String.valueOf(hideThreeDot));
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
                if (bottomFrame != null) bottomFrame.setVisibility(View.GONE);
                if (bottomHandleView != null) bottomHandleView.setVisibility(View.GONE);
                if (bottomHandleLongView != null) bottomHandleLongView.setVisibility(View.GONE);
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
