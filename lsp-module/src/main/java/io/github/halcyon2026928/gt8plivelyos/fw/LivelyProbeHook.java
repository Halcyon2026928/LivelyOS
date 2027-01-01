package io.github.halcyon2026928.gt8plivelyos.fw;

import android.graphics.Rect;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.MotionEvent;

import java.util.List;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 灵动窗口链路只读探针。
 *
 * <p>只挂 after/before 打日志，不改任何参数、返回值与分支，因此对官方逻辑零影响。
 * 日志统一走 {@link XposedBridge#log(String)}，落到 /data/adb/lspd/log/modules_*.log。
 *
 * <p>覆盖点：球点击门限（onSingleTapUp / onFling）、坞窗开关（showView / hideView）、
 * 球显隐（hideFloatHandleView / showFloatHandleView）、标题栏显隐（caption 两处）、
 * 后台运行与最小化策略入口（ExitFlexibleTaskToBack/FloatStrategy.handleEvent）。</p>
 *
 * <p>带两级限流：同 key 300ms 去重 + 每 60s 最多 300 条，避免刷爆日志。</p>
 */
public final class LivelyProbeHook {

    private static final String TAG = "[LivelyProbe]";
    private static final long DEDUP_MS = 300L;
    private static final long WINDOW_MS = 60000L;
    private static final int WINDOW_LIMIT = 300;

    private static final ConcurrentHashMap<String, Long> sLastLog = new ConcurrentHashMap<>();
    private static final java.util.Set<String> sCropSeen =
            java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>());
    private static int sCropLogged;
    private static long sWindowStart;
    private static int sWindowCount;
    private static int sHookedOk;
    private static int sHookedFail;

    // 自由小窗收球动画的深层探针状态（只在 defaultCallAnimationStart→End 期间有效）
    private static volatile Object sFreeMask;
    private static volatile Object sFreeLeash;
    private static volatile Object sFreeTask;
    private static volatile Object sFreeIcon;
    private static volatile boolean sFreeActive;
    private static volatile int sFreeFrame;
    private static volatile int sMaskLayerId = -1;
    private static volatile int sLeashLayerId = -1;

    private ClassLoader mCl;

    public void install(ClassLoader cl) {
        mCl = cl;
        long t0 = SystemClock.elapsedRealtime();
        hookTap();
        hookFling();
        hookDock();
        hookLivelyCard();
        hookRotationPark();
        hookBall();
        hookBallView();
        hookBallBg();
        hookRtCrop();
        hookCaption();
        hookCaptionTiming();
        hookTaskEvent();
        hookExit();
        hookBgRun();
        hookBallVis();
        hookBallPos();
        hookBallMove();
        hookSpecMode();
        hookCrop();
        hookClipGeo();
        hookCardLayers();
        hookCardShadow();
        hookGrayHit();
        hookFreeWindowLayers();
        XposedBridge.log(TAG + " install done: ok=" + sHookedOk + " fail=" + sHookedFail
                + " cost=" + (SystemClock.elapsedRealtime() - t0) + "ms");
    }

    // ---------------- 球点击门限 ----------------

    private void hookTap() {
        Class<?> c = XposedHelpers.findClassIfExists("com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (c == null) {
            log("miss-tap", "FloatHandleView missing");
            return;
        }
        hook(c, "onSingleTapUp", new Object[]{MotionEvent.class}, new XC_MethodHook() {
            @Override
            protected void afterHookedMethod(MethodHookParam param) {
                log("tap", "tap->ret=" + param.getResult() + " | " + snapshot());
            }
        }, "onSingleTapUp");
    }

    private void hookFling() {
        Class<?> c = XposedHelpers.findClassIfExists("com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (c == null) {
            return;
        }
        hook(c, "onFling", new Object[]{MotionEvent.class, MotionEvent.class, float.class, float.class},
                new XC_MethodHook() {
                    @Override
                    protected void afterHookedMethod(MethodHookParam param) {
                        log("fling", "fling->ret=" + param.getResult() + " | " + snapshot());
                    }
                }, "onFling");
    }

    /** 球点击瞬间的 lively 门限快照，对应官方 onSingleTapUp 的四个判定项。 */
    private String snapshot() {
        try {
            String support = "?";
            Class<?> util = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleWindowUtils", mCl);
            if (util != null) {
                support = String.valueOf(XposedHelpers.callStaticMethod(util, "isSupportLivelyUI"));
            }
            int listSize = -1;
            int type = -1;
            int livelySize = -1;
            Class<?> fhc = XposedHelpers.findClassIfExists("com.android.server.wm.FloatHandleController", mCl);
            if (fhc != null) {
                Object inst = XposedHelpers.callStaticMethod(fhc, "getInstance");
                if (inst != null) {
                    Object ls = XposedHelpers.callMethod(inst, "getLivelySize");
                    if (ls instanceof Integer) {
                        livelySize = (Integer) ls;
                    }
                    Object list = XposedHelpers.callMethod(inst, "getFloatHandleInfoList");
                    if (list instanceof List) {
                        List<?> l = (List<?>) list;
                        listSize = l.size();
                        if (!l.isEmpty()) {
                            try {
                                type = XposedHelpers.getIntField(l.get(0), "type");
                            } catch (Throwable ignored) {
                            }
                        }
                    }
                }
            }
            String run = "?";
            Class<?> obs = XposedHelpers.findClassIfExists("com.android.server.wm.OplusZoomSettingsObserver", mCl);
            if (obs != null) {
                Object oi = XposedHelpers.callStaticMethod(obs, "getInstance");
                if (oi != null) {
                    run = String.valueOf(XposedHelpers.callMethod(oi, "getLivelyRunEnable"));
                }
            }
            return "support=" + support + " listSize=" + listSize + " run=" + run
                    + " livelySize=" + livelySize + " type=" + type;
        } catch (Throwable t) {
            return "snapshotErr=" + t;
        }
    }

    // ---------------- 坞窗开关 ----------------

    private void hookDock() {
        Class<?> mgr = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleViewManager", mCl);
        if (mgr != null) {
            hook(mgr, "onFloatHandleViewSingleTapUp", new Object[]{}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    log("dockTap", "dock tap -> open lively panel");
                }
            }, "onFloatHandleViewSingleTapUp");
        }

        Class<?> lively = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", mCl);
        if (lively == null) {
            log("miss-dock", "LivelyFloatHandleViewManager missing");
            return;
        }
        hook(lively, "showView", new Object[]{int.class, List.class}, new XC_MethodHook() {
            private static final String TAG2 = "dockShow";

            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                Object list = param.args.length > 1 ? param.args[1] : null;
                int size = list instanceof List ? ((List<?>) list).size() : -1;
                TL_T0.set(SystemClock.elapsedRealtime());
                log(TAG2, "showView side=" + param.args[0] + " size=" + size
                        + " t=" + SystemClock.elapsedRealtime());
            }

            @Override
            protected void afterHookedMethod(MethodHookParam param) {
                Long t0 = TL_T0.get();
                TL_T0.remove();
                long d = t0 == null ? -1 : SystemClock.elapsedRealtime() - t0;
                log("dockShowCost" + d, "DOCK showView cost=" + d + "ms");
            }
        }, "LivelyManager.showView");
        hook(lively, "hideView", new Object[]{}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                log("dockHide", "hideView");
            }
        }, "LivelyManager.hideView");
    }

    // ---------------- 卡片构建链路（LivelyUi.card + 构造后 recycler 现场） ----------------

    private void hookLivelyCard() {
        Class<?> ui = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyUi", mCl);
        if (ui != null) {
            hook(ui, "card", new Object[]{android.content.Context.class, android.view.ViewGroup.class},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            Object c = param.args.length > 0 ? param.args[0] : null;
                            Object v = param.args.length > 1 ? param.args[1] : null;
                            log("cardArgs", "card ctx=" + desc(c) + " vg=" + desc(v) + " caller=" + caller8());
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            Object v = param.args.length > 1 ? param.args[1] : null;
                            String cc = "n/a";
                            String info = "";
                            try {
                                if (v instanceof android.view.ViewGroup) {
                                    android.view.ViewGroup g = (android.view.ViewGroup) v;
                                    cc = String.valueOf(g.getChildCount());
                                    android.view.View c0 = g.getChildCount() > 0 ? g.getChildAt(0) : null;
                                    info = " child0=" + (c0 == null ? "null" : c0.getClass().getSimpleName())
                                            + " bg=" + (c0 == null || c0.getBackground() == null ? "null"
                                            : c0.getBackground().getClass().getSimpleName());
                                }
                            } catch (Throwable ignored) {
                            }
                            log("cardDone", "card done childCount=" + cc + info);
                        }
                    }, "LivelyUi.card");
        } else {
            log("miss-card", "LivelyUi class missing");
        }

        Class<?> view = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleView", mCl);
        if (view == null) {
            log("miss-lfview", "LivelyFloatHandleView missing");
            return;
        }
        try {
            XposedBridge.hookAllConstructors(view, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    if (!FreeWindowHook.probeCaptureEnabled()) return;
                    Object rv = null;
                    try {
                        rv = XposedHelpers.getObjectField(param.thisObject, "mRecyclerView");
                    } catch (Throwable ignored) {
                    }
                    int cc = -1;
                    try {
                        cc = ((android.view.ViewGroup) param.thisObject).getChildCount();
                    } catch (Throwable ignored) {
                    }
                    log("lfRvState", "ctor rv=" + (rv == null ? "NULL" : "ok")
                            + " child=" + cc + " caller=" + caller8());
                }
            });
            XposedBridge.log(TAG + " hooked LivelyFloatHandleView<init>");
        } catch (Throwable t) {
            XposedBridge.log(TAG + " hook LivelyFloatHandleView<init> FAILED: " + t);
        }
    }

    private static String caller8() {
        StringBuilder sb = new StringBuilder();
        int n = 0;
        for (StackTraceElement e : Thread.currentThread().getStackTrace()) {
            String cn = e.getClassName();
            if (cn.startsWith("java.lang.Thread") || cn.startsWith("io.github.")
                    || cn.startsWith("de.robv") || cn.contains("VMStack")) {
                continue;
            }
            if (sb.length() > 0) sb.append(" | ");
            int dot = cn.lastIndexOf('.');
            sb.append(dot > 0 ? cn.substring(dot + 1) : cn)
                    .append('.').append(e.getMethodName()).append(':').append(e.getLineNumber());
            if (++n >= 8) break;
        }
        return sb.length() == 0 ? "-" : sb.toString();
    }

    // ---------------- 旋转后坞窗任务停放观测 ----------------

    private void hookRotationPark() {
        Class<?> c = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FloatHandleController", mCl);
        if (c == null) {
            log("miss-rot", "FloatHandleController missing");
            return;
        }
        hook(c, "onConfigurationChange", new Object[]{
                android.content.res.Configuration.class,
                android.content.res.Configuration.class, int.class}, new XC_MethodHook() {
            @Override
            protected void afterHookedMethod(MethodHookParam param) {
                final Object controller = param.thisObject;
                final int changes = param.args.length > 2 ? (Integer) param.args[2] : 0;
                try {
                    Object atm = XposedHelpers.getObjectField(controller, "mAtms");
                    Object handler = atm == null ? null
                            : XposedHelpers.getObjectField(atm, "mUiHandler");
                    Runnable r = new Runnable() {
                        @Override
                        public void run() {
                            dumpBallTasks(controller, changes);
                        }
                    };
                    if (handler instanceof android.os.Handler) {
                        ((android.os.Handler) handler).postDelayed(r, 800L);
                    } else {
                        r.run();
                    }
                } catch (Throwable t) {
                    log("rot-err", String.valueOf(t.getMessage()));
                }
            }
        }, "FloatHandleController.onConfigurationChange");
    }

    private void dumpBallTasks(Object controller, int changes) {
        try {
            Object listObj = XposedHelpers.getObjectField(controller, "mFloatHandleInfoList");
            if (!(listObj instanceof java.util.List)) {
                log("rot-dump", "list type bad");
                return;
            }
            java.util.List<?> list = (java.util.List<?>) listObj;
            Object atm = XposedHelpers.getObjectField(controller, "mAtms");
            Object root = XposedHelpers.getObjectField(atm, "mRootWindowContainer");
            StringBuilder sb = new StringBuilder("changes=").append(changes)
                    .append(" ball=").append(list.size());
            for (Object info : list) {
                try {
                    int id = (Integer) XposedHelpers.callMethod(info, "getTaskId");
                    Object task = XposedHelpers.callMethod(root, "anyTaskForId", id, 0);
                    if (task == null) {
                        sb.append(" | id=").append(id).append(" task=null");
                        continue;
                    }
                    Object b = XposedHelpers.callMethod(task, "getBounds");
                    Object vis = XposedHelpers.callMethod(task, "isVisible");
                    Object mode = XposedHelpers.callMethod(task, "getWindowingMode");
                    sb.append(" | id=").append(id).append(" bounds=").append(b)
                            .append(" vis=").append(vis).append(" mode=").append(mode);
                } catch (Throwable t) {
                    sb.append(" | id-err ").append(t.getMessage());
                }
            }
            log("rot-dump", sb.toString());
        } catch (Throwable t) {
            log("rot-dump-err", String.valueOf(t.getMessage()));
        }
    }

    // ---------------- 球显隐 ----------------

    private void hookBall() {
        Class<?> mgr = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleViewManager", mCl);
        if (mgr == null) {
            return;
        }
        hook(mgr, "hideFloatHandleView", new Object[]{}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                log("ballHide", "hideFloatHandleView");
            }
        }, "hideFloatHandleView");
        hook(mgr, "showFloatHandleView", new Object[]{}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                log("ballShow", "showFloatHandleView");
            }
        }, "showFloatHandleView");
    }

    // ---------------- 球内容 alpha/可见性现场（只读） ----------------

    private void hookBallView() {
        Class<?> view = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (view == null) {
            log("miss-ballview", "FloatHandleView missing");
            return;
        }
        hook(view, "setAlpha", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                float v = ((Number) param.args[0]).floatValue();
                log("ballSelfA" + q(v), "SELF setAlpha=" + f(v) + ballVisState(param.thisObject)
                        + " | " + cropCaller());
            }
        }, "FloatHandleView.setAlpha");

        hook(view, "setVisibility", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                log("ballSelfV" + param.args[0],
                        "SELF setVisibility=" + param.args[0] + ballVisState(param.thisObject));
            }
        }, "FloatHandleView.setVisibility");

        hook(view, "checkAndUpdateVisibility", new Object[]{int.class, boolean.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        log("ballChkIn" + param.args[0] + param.args[1],
                                "SELF checkVisIN mode=" + param.args[0] + " force=" + param.args[1]
                                        + " visBefore=" + fi(param.thisObject, "getVisibility")
                                        + ballVisState(param.thisObject));
                    }

                    @Override
                    protected void afterHookedMethod(MethodHookParam param) {
                        log("ballChk" + param.args[0] + param.args[1],
                                "SELF checkVisOUT mode=" + param.args[0] + " force=" + param.args[1]
                                        + " visAfter=" + fi(param.thisObject, "getVisibility")
                                        + ballVisState(param.thisObject));
                    }
                }, "FloatHandleView.checkAndUpdateVisibility");

        Class<?> info = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleInfo", mCl);
        if (info != null) {
            hook(view, "updateViewForIncrease", new Object[]{info}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    log("ballInc", "SELF updateViewForIncrease in" + ballVisState(param.thisObject));
                }

                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    log("ballIncOut", "SELF updateViewForIncrease out" + ballVisState(param.thisObject));
                }
            }, "FloatHandleView.updateViewForIncrease");
        }

        // 系统侧要求球落到哪个坐标（动画目标），这是判断“落点是否把球推出屏外”的直接依据
        hook(view, "updateCurrentPosition", new Object[]{float.class, float.class, int.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        float x = ((Number) param.args[0]).floatValue();
                        float y = ((Number) param.args[1]).floatValue();
                        log("pos" + (int) x + "," + (int) y + "," + param.args[2],
                                "SELF POS to=(" + f(x) + "," + f(y) + ") argMode=" + param.args[2]
                                        + ballVisState(param.thisObject));
                    }
                }, "FloatHandleView.updateCurrentPosition");

        // 进入某个 mode 的初始化：落点 + alpha + 可见性都是在这里定档
        if (info != null) {
            hook(view, "initState", new Object[]{info, int.class, int.class},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            log("init" + param.args[1] + "," + param.args[2],
                                    "SELF initState toMode=" + param.args[1] + " arg=" + param.args[2]
                                            + " info=" + infoBrief(param.args[0])
                                            + ballVisState(param.thisObject));
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            log("initOut" + param.args[1],
                                    "SELF initStateOUT toMode=" + param.args[1]
                                            + ballVisState(param.thisObject));
                        }
                    }, "FloatHandleView.initState");
        }

        Class<?> prop = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleViewSpringAnimation$FloatHandleViewTAlphaProperty",
                mCl);
        if (prop == null) {
            log("miss-talpha", "FloatHandleViewTAlphaProperty missing");
            return;
        }
        hook(prop, "setValue", new Object[]{android.view.View.class, float.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        float v = ((Number) param.args[1]).floatValue();
                        log("tal" + q(v), "CONTAINER translationAlpha=" + f(v)
                                + lightState(param.args[0]));
                    }
                }, "TAlphaProperty.setValue");

        for (String pn : new String[]{"TX", "TY", "SX", "SY"}) {
            Class<?> pc = XposedHelpers.findClassIfExists(
                    "com.android.server.wm.floathandle.FloatHandleViewSpringAnimation$FloatHandleView"
                            + pn + "Property", mCl);
            if (pc == null) {
                log("miss-" + pn, pn + " missing");
                continue;
            }
            final String key = pn.toLowerCase();
            hook(pc, "setValue", new Object[]{android.view.View.class, float.class},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            float v = ((Number) param.args[1]).floatValue();
                            log(key + q(v), "CONTAINER " + key + "=" + f(v)
                                    + lightState(param.args[0]));
                        }
                    }, key + "Property.setValue");
        }
    }

    // ---------------- 悬浮球背景层探针 ----------------
    //
    // 悬浮球是独立的全屏 window（OplusOSZoomFloatHandleView），球的白底不是图标本身，
    // 而是 mFloatHandleViewContainer（FrameLayout）的纯色背景 + OplusOutlineAdapter 平滑圆角
    // outline + clipToOutline + elevation 阴影。这里只记录这层的实际状态：
    //   outline 每次计算的 (w,h,weight,rect/半径/path/alpha)、背景色、裁剪开关、缩放/透明度。
    // 目的：对比“第一次收球（有灰直角）”和“第二次（无灰直角）”两次这个容器差在哪。

    private static Object sBallBgRoot;

    private void hookBallBg() {
        Class<?> view = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (view == null) {
            log("miss-ballbg", "BALLBG FloatHandleView missing");
            return;
        }
        try {
            XposedBridge.hookAllConstructors(view, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    sBallBgRoot = param.thisObject;
                    log("ballBgNew", "BALLBG new" + containerState(param.thisObject));
                }
            });
        } catch (Throwable t) {
            XposedBridge.log(TAG + " BALLBG ctor hook fail=" + t);
        }

        Class<?> prov = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView$1", mCl);
        if (prov != null) {
            hook(prov, "getOutline", new Object[]{android.view.View.class, android.graphics.Outline.class},
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                android.view.View v = (android.view.View) param.args[0];
                                Object w = fieldOf(param.thisObject, "val$finalWeight");
                                log("ballOutline" + v.getWidth() + "x" + v.getHeight() + f(w),
                                        "BALLBG outline wh=" + v.getWidth() + "x" + v.getHeight()
                                                + " weight=" + f(w)
                                                + " clip=" + v.getClipToOutline()
                                                + " bg=" + bgOf(v)
                                                + " sx=" + f(v.getScaleX()) + " sy=" + f(v.getScaleY())
                                                + " ta=" + f(v.getTransitionAlpha())
                                                + " el=" + f(v.getElevation())
                                                + " o=" + outlineOf((android.graphics.Outline) param.args[1]));
                            } catch (Throwable t) {
                                XposedBridge.log(TAG + " BALLBG outline hook err=" + t);
                            }
                        }
                    }, "FloatHandleView$1.getOutline");
        } else {
            log("miss-ballbg-prov", "BALLBG FloatHandleView$1 missing");
        }

        // 容器白底就是一句 setBackgroundColor，任何一次重设都记（含 refresh / 模式切换）
        try {
            XposedBridge.hookAllMethods(android.view.View.class, "setBackgroundColor",
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                android.view.View v = (android.view.View) param.thisObject;
                                if (!inBallTree(v)) return;
                                int c = ((Number) param.args[0]).intValue();
                                log("ballBgColor" + Integer.toHexString(c)
                                                + v.getWidth() + "x" + v.getHeight(),
                                        "BALLBG bgcolor " + v.getClass().getSimpleName()
                                                + " wh=" + v.getWidth() + "x" + v.getHeight()
                                                + " color=#" + Integer.toHexString(c)
                                                + " a=" + f(android.graphics.Color.alpha(c) / 255f)
                                                + " clip=" + v.getClipToOutline()
                                                + " el=" + f(v.getElevation()));
                            } catch (Throwable ignored) {
                            }
                        }
                    });
        } catch (Throwable t) {
            XposedBridge.log(TAG + " BALLBG bgcolor hook fail=" + t);
        }

        // 球真正显示出来的那一刻，把容器状态打一遍（“灰直角有没有”的现场）
        hook(view, "setVisibility", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                int vis = ((Number) param.args[0]).intValue();
                if (vis == android.view.View.VISIBLE) {
                    log("ballBgShow", "BALLBG show" + containerState(param.thisObject));
                    try {
                        StringBuilder sb = new StringBuilder();
                        viewTree((android.view.View) param.thisObject, 0, new int[]{0}, sb);
                        if (sb.length() > 0) {
                            log("ballBgTree", "BALLBG tree" + sb);
                        }
                    } catch (Throwable ignored) {
                    }
                }
            }
        }, "FloatHandleView.setVisibility(bg)");

        // 背景被替换成什么（磨砂 drawable / 纯色），以及 drawable 自己算出来的 bounds
        try {
            XposedBridge.hookAllMethods(android.view.View.class, "setBackground",
                    new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                android.view.View v = (android.view.View) param.thisObject;
                                if (!inBallTree(v)) return;
                                android.graphics.drawable.Drawable d =
                                        (android.graphics.drawable.Drawable) param.args[0];
                                String bounds = "-";
                                if (d != null) {
                                    android.graphics.Rect r = d.getBounds();
                                    bounds = r.toShortString();
                                }
                                log("ballSetBg" + bgOf(v) + v.getWidth() + "x" + v.getHeight(),
                                        "BALLBG setBackground " + v.getClass().getSimpleName()
                                                + " wh=" + v.getWidth() + "x" + v.getHeight()
                                                + " drawable=" + (d == null ? "null" : d.getClass().getName())
                                                + " bounds=" + bounds
                                                + " clip=" + v.getClipToOutline()
                                                + " o=" + outlineOfV(v));
                            } catch (Throwable ignored) {
                            }
                        }
                    });
        } catch (Throwable t) {
            XposedBridge.log(TAG + " BALLBG setBackground hook fail=" + t);
        }

        // 磨砂背景的装配入口：setBlurBackground(container, ctx)
        Class<?> blurUtil = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.OplusBlurViewUtils", mCl);
        if (blurUtil != null) {
            try {
                XposedBridge.hookAllMethods(blurUtil, "setBlurBackground",
                        new XC_MethodHook() {
                            @Override
                            protected void afterHookedMethod(MethodHookParam param) {
                                try {
                                    android.view.View v = (android.view.View) param.args[0];
                                    log("ballBlurBg" + v.getWidth() + "x" + v.getHeight(),
                                            "BALLBG blurBg target=" + v.getClass().getSimpleName()
                                                    + " wh=" + v.getWidth() + "x" + v.getHeight()
                                                    + " attached=" + v.isAttachedToWindow()
                                                    + " clip=" + v.getClipToOutline()
                                                    + " bg=" + bgOf(v)
                                                    + " o=" + outlineOfV(v));
                                } catch (Throwable ignored) {
                                }
                            }
                        });
            } catch (Throwable t) {
                XposedBridge.log(TAG + " BALLBG blurBg hook fail=" + t);
            }
        } else {
            log("miss-ballbg-blur", "BALLBG OplusBlurViewUtils missing");
        }

        // 磨砂参数落在 ViewRootManager 上：半径/参数/兜底色
        Class<?> vrm = XposedHelpers.findClassIfExists("com.oplus.view.ViewRootManager", mCl);
        if (vrm != null) {
            for (String m : new String[]{"setBlurRadius", "setBlurParams", "setColor"}) {
                try {
                    XposedBridge.hookAllMethods(vrm, m, new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            try {
                                android.view.View v = (android.view.View) fieldOf(
                                        param.thisObject, "mView");
                                if (v == null || !inBallTree(v)) return;
                                log("ballVrm" + param.method.getName() + valueKey(param.args),
                                        "BALLBG vrm " + param.method.getName()
                                                + " args=" + (param.args.length > 0 ? param.args[0] : "-")
                                                + " on=" + v.getClass().getSimpleName()
                                                + " " + v.getWidth() + "x" + v.getHeight());
                            } catch (Throwable ignored) {
                            }
                        }
                    });
                } catch (Throwable t) {
                    XposedBridge.log(TAG + " BALLBG vrm." + m + " hook fail=" + t);
                }
            }
        } else {
            log("miss-ballbg-vrm", "BALLBG ViewRootManager missing");
        }
    }

    private static String outlineOfV(android.view.View v) {
        try {
            Object p = v.getOutlineProvider();
            android.graphics.Outline o = new android.graphics.Outline();
            p.getClass().getMethod("getOutline", android.view.View.class, android.graphics.Outline.class)
                    .invoke(p, v, o);
            return outlineOf(o);
        } catch (Throwable t) {
            return "err:" + t.getClass().getSimpleName();
        }
    }

    private static boolean inBallTree(android.view.View v) {
        android.view.View p = v;
        for (int i = 0; i < 12 && p != null; i++) {
            if ("FloatHandleView".equals(p.getClass().getSimpleName())) return true;
            android.view.ViewParent pp = p.getParent();
            p = pp instanceof android.view.View ? (android.view.View) pp : null;
        }
        return false;
    }

    private static String containerState(Object root) {
        Object cont = field(root, "mFloatHandleViewContainer");
        if (!(cont instanceof android.view.View)) return " cont=null";
        android.view.View v = (android.view.View) cont;
        StringBuilder sb = new StringBuilder();
        sb.append(" cont=").append(v.getWidth()).append("x").append(v.getHeight())
                .append(" l/t=").append(v.getLeft()).append(",").append(v.getTop())
                .append(" vis=").append(v.getVisibility())
                .append(" a=").append(f(v.getAlpha()))
                .append(" ta=").append(f(v.getTransitionAlpha()))
                .append(" sx=").append(f(v.getScaleX())).append(" sy=").append(f(v.getScaleY()))
                .append(" x=").append(f(v.getX())).append(" y=").append(f(v.getY()))
                .append(" clip=").append(v.getClipToOutline())
                .append(" el=").append(f(v.getElevation()))
                .append(" bg=").append(bgOf(v));
        try {
            Object p = v.getOutlineProvider();
            android.graphics.Outline o = new android.graphics.Outline();
            p.getClass().getMethod("getOutline", android.view.View.class, android.graphics.Outline.class)
                    .invoke(p, v, o);
            sb.append(" o=").append(outlineOf(o));
        } catch (Throwable t) {
            sb.append(" o=err:").append(t.getClass().getSimpleName());
        }
        return sb.toString();
    }

    private static String outlineOf(android.graphics.Outline o) {
        if (o == null) return "null";
        try {
            android.graphics.Rect r = new android.graphics.Rect();
            boolean hasRect = o.getRect(r);
            Object path = fieldOf(o, "mPath");
            String mode = path != null ? "path"
                    : (hasRect ? (o.getRadius() > 0f ? "round" : "rect") : "empty");
            return "mode=" + mode
                    + " rect=" + (hasRect ? r.toShortString() : "-")
                    + " r=" + f(o.getRadius())
                    + " a=" + f(o.getAlpha())
                    + " empty=" + o.isEmpty();
        } catch (Throwable t) {
            return "err:" + t.getClass().getSimpleName();
        }
    }

    /**
     * 最近一次见到的 FloatHandleView。动画属性 setValue 回调拿到的只有容器 View，
     * 靠这个引用才能把 mode 等状态补齐（否则会撞 NoSuchFieldError，整段现场丢失）。
     */
    private static volatile Object sLastBall;

    /** 兼容传入 FloatHandleView / 它的容器 / 图标列表，统一回到 FloatHandleView。 */
    private static Object ballOf(Object any) {
        if (any == null) {
            return sLastBall;
        }
        if (any.getClass().getName().equals("com.android.server.wm.floathandle.FloatHandleView")) {
            sLastBall = any;
            return any;
        }
        if (any instanceof android.view.View) {
            Object p = ((android.view.View) any).getParent();
            int guard = 0;
            while (p != null && guard++ < 8) {
                if (p.getClass().getName().equals("com.android.server.wm.floathandle.FloatHandleView")) {
                    sLastBall = p;
                    return p;
                }
                p = p instanceof android.view.View ? ((android.view.View) p).getParent() : null;
            }
        }
        return sLastBall;
    }

    /**
     * 球现场：视图状态 + WindowParams + 容器几何 + 图标列表几何 + 第一个图标的实际落位 + 布局参数。
     *
     * <p>每个字段单独 try，任何一个取不到都不会拖掉整行，避免出现 "mode= err=" 这种残缺现场。
     */
    private static String ballVisState(Object any) {
        Object ball = ballOf(any);
        StringBuilder sb = new StringBuilder();
        if (ball != null) {
            sb.append(" mode=").append(iField(ball, "mCurrentMode"))
                    .append(" next=").append(iField(ball, "mChangingToNextMode"))
                    .append(" mv=").append(bField(ball, "mVisible"))
                    .append(" fh=").append(bField(ball, "mForceHidden"))
                    .append(" a=").append(ff(ball, "getAlpha"))
                    .append(" vis=").append(fi(ball, "getVisibility"))
                    .append(" wp=").append(winParams(ball));
        }
        Object cont = null;
        if (any != null && "android.widget.FrameLayout".equals(any.getClass().getName())) {
            cont = any;
        } else if (ball != null) {
            cont = field(ball, "mFloatHandleViewContainer");
        }
        if (cont != null) {
            sb.append(" | cont[").append(fi(cont, "getX")).append(",").append(fi(cont, "getY"))
                    .append(" tx").append(ff(cont, "getTranslationX"))
                    .append(" ty").append(ff(cont, "getTranslationY"))
                    .append(" ").append(fi(cont, "getWidth")).append("x").append(fi(cont, "getHeight"))
                    .append(" a").append(ff(cont, "getAlpha")).append(" ta").append(ff(cont, "getTransitionAlpha"))
                    .append(" v").append(fi(cont, "getVisibility"))
                    .append(" pad").append(pads(cont))
                    .append(" sc").append(ff(cont, "getScaleX")).append("/").append(ff(cont, "getScaleY"))
                    .append("]");
        }
        if (ball != null) {
            Object list = field(ball, "mFloatIconListAnimationLayout");
            if (list != null) {
                sb.append(" | list[").append(fi(list, "getX")).append(",").append(fi(list, "getY"))
                        .append(" tx").append(ff(list, "getTranslationX"))
                        .append(" ty").append(ff(list, "getTranslationY"))
                        .append(" ").append(fi(list, "getWidth")).append("x").append(fi(list, "getHeight"))
                        .append(" a").append(ff(list, "getAlpha")).append(" v").append(fi(list, "getVisibility"))
                        .append(" n").append(fi(list, "getChildCount"))
                        .append(" sc").append(ff(list, "getScaleX")).append("/").append(ff(list, "getScaleY"))
                        .append(" c0=").append(child0(list)).append("]");
            }
            Object ad = field(ball, "mIconListAdapter");
            if (ad != null) {
                sb.append(" items=").append(fi(ad, "getItemCount"));
            }
            sb.append(" | vclp=").append(lpDump(field(ball, "mViewContainerLayoutParams")))
                    .append(" iclp=").append(lpDump(field(ball, "mIconContainerLayoutParams")));
        }
        return sb.toString();
    }

    private static Object field(Object target, String name) {
        if (target == null) {
            return null;
        }
        try {
            return XposedHelpers.getObjectField(target, name);
        } catch (Throwable t) {
            return null;
        }
    }

    private static String iField(Object target, String name) {
        try {
            return String.valueOf(XposedHelpers.getIntField(target, name));
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String bField(Object target, String name) {
        try {
            Object v = XposedHelpers.getObjectField(target, name);
            return v instanceof Boolean ? String.valueOf(v) : "?";
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String fi(Object target, String method) {
        try {
            Object v = XposedHelpers.callMethod(target, method);
            return v instanceof Number ? String.valueOf(((Number) v).intValue()) : "?";
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String ff(Object target, String method) {
        try {
            Object v = XposedHelpers.callMethod(target, method);
            return v instanceof Number ? String.format(java.util.Locale.US, "%.1f",
                    ((Number) v).floatValue()) : "?";
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String pads(Object v) {
        try {
            android.view.View view = (android.view.View) v;
            return "(" + view.getPaddingLeft() + "," + view.getPaddingTop() + ","
                    + view.getPaddingRight() + "," + view.getPaddingBottom() + ")";
        } catch (Throwable t) {
            return "?";
        }
    }

    /** 第一个图标的真实落位：x/y 是相对图标列表的，配合容器 tx 就能算出屏内可见多少。 */
    private static String child0(Object list) {
        try {
            Object c = XposedHelpers.callMethod(list, "getChildAt", 0);
            if (!(c instanceof android.view.View)) {
                return "none";
            }
            android.view.View cv = (android.view.View) c;
            return cv.getX() + "," + cv.getY() + " " + cv.getWidth() + "x" + cv.getHeight()
                    + " tx" + ff(cv, "getTranslationX") + " a" + ff(cv, "getAlpha")
                    + " v" + cv.getVisibility();
        } catch (Throwable t) {
            return "err";
        }
    }

    private static String winParams(Object ball) {
        Object wp = field(ball, "mWindowParams");
        if (wp == null) {
            return "?";
        }
        return "[" + intOf(wp, "x") + "," + intOf(wp, "y") + " "
                + intOf(wp, "width") + "x" + intOf(wp, "height") + "]";
    }

    private static String lpDump(Object lp) {
        if (lp == null) {
            return "?";
        }
        return intOf(lp, "width") + "x" + intOf(lp, "height")
                + " m" + intOf(lp, "leftMargin") + "/" + intOf(lp, "topMargin")
                + "/" + intOf(lp, "rightMargin") + "/" + intOf(lp, "bottomMargin")
                + " g" + intOf(lp, "gravity");
    }

    /** 反射读 int 字段（含父类），读不到给 "?"。 */
    private static String intOf(Object target, String name) {
        for (Class<?> c = target.getClass(); c != null; c = c.getSuperclass()) {
            try {
                java.lang.reflect.Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return String.valueOf(f.getInt(target));
            } catch (NoSuchFieldException ignore) {
                // 往父类继续找
            } catch (Throwable t) {
                return "?";
            }
        }
        return "?";
    }

    /** 反射读 float 字段（含父类）。 */
    private static String floatOf(Object target, String name) {
        for (Class<?> c = target.getClass(); c != null; c = c.getSuperclass()) {
            try {
                java.lang.reflect.Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return String.format(java.util.Locale.US, "%.3f", f.getFloat(target));
            } catch (NoSuchFieldException ignore) {
                // 往父类继续找
            } catch (Throwable t) {
                return "?";
            }
        }
        return "?";
    }

    /** FloatHandleInfo 摘要：taskId / side / type / scaleY / bounds。 */
    private static String infoBrief(Object info) {
        if (info == null) {
            return "null";
        }
        Object bounds = field(info, "mLaunchBounds");
        Object fti = field(info, "flexibleTaskInfo");
        return "{task=" + iField(info, "taskId") + " side=" + iField(info, "side")
                + " type=" + iField(info, "type") + " scaleY=" + floatOf(info, "scaleY")
                + " launch=" + (bounds instanceof Rect ? ((Rect) bounds).toShortString() : "null")
                + " ftiScale=" + (fti == null ? "null" : floatOf(fti, "mScale")) + "}";
    }

    /** 每帧日志专用：只取少量便宜字段，避免整段现场拖慢动画。 */
    private static String lightState(Object any) {
        Object ball = ballOf(any);
        if (ball == null) {
            return " mode=?";
        }
        StringBuilder sb = new StringBuilder();
        sb.append(" mode=").append(iField(ball, "mCurrentMode"))
                .append(" next=").append(iField(ball, "mChangingToNextMode"))
                .append(" mv=").append(bField(ball, "mVisible"));
        Object cont = field(ball, "mFloatHandleViewContainer");
        if (cont != null) {
            sb.append(" cX=").append(fi(cont, "getX"))
                    .append(" cV=").append(fi(cont, "getVisibility"))
                    .append(" cTA=").append(ff(cont, "getTransitionAlpha"));
        }
        return sb.toString();
    }

    /** alpha 量化到 0.1，配合去重限流，避免每帧刷日志。 */
    private static int q(float v) {
        return Math.round(v * 10f);
    }

    private static String f(Object v) {
        if (v instanceof Number) {
            return String.format(java.util.Locale.US, "%.3f", ((Number) v).floatValue());
        }
        return String.valueOf(v);
    }

    // ---------------- A17 SurfaceView RT 自动裁剪中和 ----------------
    //
    // A17(SDK37) 起 SurfaceView 由 RenderThread 驱动裁剪：
    // mRtDrivenClipping = Flags.clipSurfaceviews()；
    // SurfaceViewPositionUpdateListener.positionChanged() 每次位置更新都会用
    // mRTLastSetCrop（SurfaceView 相对父层的交集）重设一次 setCrop，
    // 结果系统侧对同一个图层写的 crop 下一帧就被覆盖（A16/UI7 没有这套机制）。
    //
    // 这里的做法：只对坞窗/灵动窗口这条链上的图层（名字含 OplusOSZoomFloatHandleView /
    // LivelyFloatHandleView），把 RenderThread 发起的 setCrop 中和掉（不写入事务），
    // 使系统侧 crop 得以保留；非 RT 线程（框架自己）的 setCrop 一律放行，并单独记 fwcrop 日志。
    private void hookRtCrop() {
        Class<?> tx = XposedHelpers.findClassIfExists(
                "android.view.SurfaceControl$Transaction", mCl);
        if (tx == null) {
            log("miss-rtcrop", "SurfaceControl$Transaction missing");
            return;
        }
        XposedBridge.hookAllMethods(tx, "setCrop", new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam param) {
                try {
                    Object[] a = param.args;
                    if (a == null || a.length < 2) return;
                    String name = scName(a[0]);
                    if (!name.contains("OplusOSZoomFloatHandleView")
                            && !name.contains("LivelyFloatHandleView")) {
                        return;
                    }
                    String val;
                    if (a.length == 5) {
                        val = "f[" + a[1] + "," + a[2] + "," + a[3] + "," + a[4] + "]";
                    } else if (a.length == 2) {
                        val = "r[" + a[1] + "]";
                    } else {
                        val = a.length + "args";
                    }
                    String thr = Thread.currentThread().getName();
                    boolean rt = thr != null
                            && thr.toLowerCase(java.util.Locale.US).contains("render");
                    log((rt ? "rtcrop" : "fwcrop") + name + val,
                            (rt ? "RT " : "FW ") + "setCrop sc=" + name + " v=" + val
                                    + " thr=" + thr);
                } catch (Throwable t) {
                    XposedBridge.log(TAG + " rtcrop err=" + t);
                }
            }
        });
        XposedBridge.log(TAG + " rt-crop hook installed");
    }

    // ---------------- 坞窗开启耗时探针（只读，不改逻辑） ----------------
    //
    // logcat 里开坞窗时的慢派发是：
    //   Slow dispatch (android.ui) -> FlexibleTaskController$$ExternalSyntheticLambda128
    //   -> lambda$initOrUpdateFlexibleCaptionView$44 -> FlexibleCaptionView.initCaptionViewAndAttachToTask
    // 整段 130~144ms。这里把整段和它的三个重活子步骤各计一次耗时，用于定位热点，
    // 只在 >=25ms 时打一行，避免刷日志。

    private static final ThreadLocal<Long> TL_T0 = new ThreadLocal<>();

    private static final class TimeHook extends XC_MethodHook {
        private final String mLabel;
        private final int mMinMs;

        TimeHook(String label, int minMs) {
            mLabel = label;
            mMinMs = minMs;
        }

        @Override
        protected void beforeHookedMethod(MethodHookParam param) {
            TL_T0.set(SystemClock.elapsedRealtime());
        }

        @Override
        protected void afterHookedMethod(MethodHookParam param) {
            Long t0 = TL_T0.get();
            TL_T0.remove();
            if (t0 == null) {
                return;
            }
            long d = SystemClock.elapsedRealtime() - t0;
            if (d < mMinMs) {
                return;
            }
            log("cost" + mLabel + d, mLabel + " cost=" + d + "ms thr="
                    + Thread.currentThread().getName());
        }
    }

    private void hookCaptionTiming() {
        Class<?> taskCls = XposedHelpers.findClassIfExists("com.android.server.wm.Task", mCl);
        Class<?> fcv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleCaptionView", mCl);
        if (fcv != null && taskCls != null) {
            hook(fcv, "initCaptionViewAndAttachToTask", new Object[]{taskCls, Rect.class},
                    new TimeHook("CAP initCaptionViewAndAttachToTask", 25), "cap.init");
        } else {
            XposedBridge.log(TAG + " cap timing: FlexibleCaptionView/Task missing");
        }
        hookAllTimed(XposedHelpers.findClassIfExists(
                        "android.view.FlexibleTaskExtraViewManager", mCl),
                "setView", "CAP setView");
        hookAllTimed(XposedHelpers.findClassIfExists(
                        "com.android.server.wm.FlexibleTaskIndicatorWindowManager", mCl),
                "attachHostSurface", "CAP attachHostSurface");
    }

    private void hookAllTimed(Class<?> clazz, String method, String label) {
        if (clazz == null) {
            XposedBridge.log(TAG + " timed skip " + label + " (class missing)");
            return;
        }
        try {
            java.util.Set<?> hooked = XposedBridge.hookAllMethods(clazz, method,
                    new TimeHook(label, 25));
            XposedBridge.log(TAG + " timed hook " + label + " -> "
                    + (hooked == null ? -1 : hooked.size()));
        } catch (Throwable t) {
            XposedBridge.log(TAG + " timed hook " + label + " FAILED: " + t);
        }
    }

    // ---------------- 标题栏显隐 ----------------

    private void hookCaption() {
        Class<?> taskCls = XposedHelpers.findClassIfExists("com.android.server.wm.Task", mCl);
        if (taskCls == null) {
            log("miss-caption", "Task class missing");
            return;
        }
        Class<?> ftc = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleTaskController", mCl);
        if (ftc != null) {
            hook(ftc, "updateFlexibleTaskCaptionVisibleIfNeed",
                    new Object[]{taskCls, boolean.class}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            log("capIfNeed", "captionIfNeed visible=" + param.args[1]);
                        }
                    }, "updateFlexibleTaskCaptionVisibleIfNeed");
        }
        Class<?> view = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleCaptionView", mCl);
        if (view != null) {
            hook(view, "updateFlexibleTaskCaptionVisible",
                    new Object[]{taskCls, boolean.class}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            log("capView", "captionView visible=" + param.args[1]);
                        }
                    }, "FlexibleCaptionView.update");

            hook(view, "updateThreeButtonVisibility", new Object[]{boolean.class}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    String detail;
                    try {
                        Object self = param.thisObject;
                        Object handle = XposedHelpers.getObjectField(self, "mHandleView");
                        Object full = XposedHelpers.getObjectField(self, "mFullView");
                        Object close = XposedHelpers.getObjectField(self, "mCloseView");
                        Object frame = XposedHelpers.getObjectField(self, "mThreeButtonFrame");
                        Object ctrl = XposedHelpers.getObjectField(self, "mControlView");
                        Object bottom = XposedHelpers.getObjectField(self, "mBottomFrame");
                        boolean disable = false;
                        java.lang.reflect.Field df = XposedHelpers.findFieldIfExists(self.getClass(), "mCaptionUpdateDisable");
                        if (df != null) {
                            df.setAccessible(true);
                            disable = df.getBoolean(self);
                        }
                        detail = " handle=" + (handle != null) + " full=" + (full != null)
                                + " close=" + (close != null) + " frame=" + (frame != null)
                                + " ctrl=" + (ctrl != null) + " bottom=" + (bottom != null)
                                + " disable=" + disable;
                        if (frame != null) {
                            detail = detail + " frameVis=" + XposedHelpers.callMethod(frame, "getVisibility");
                        }
                    } catch (Throwable t) {
                        detail = " err=" + t;
                    }
                    log("threeBtn", "threeButton visible=" + param.args[0] + detail);
                }
            }, "updateThreeButtonVisibility");
        }

        Class<?> helper = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleTaskAnimationHelper", mCl);
        if (helper != null && view != null) {
            hook(helper, "hideFlexibleCaptionView", new Object[]{view}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    log("capHide", "hideFlexibleCaptionView called");
                }
            }, "hideFlexibleCaptionView");
        }

        Class<?> specBuilder = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleFloatHandleAnimationSpec$Builder", mCl);
        if (specBuilder != null) {
            hook(specBuilder, "setStartBounds", new Object[]{Rect.class}, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    log("boundsS", "startBounds=" + param.args[0] + " t=" + SystemClock.elapsedRealtime());
                }
            }, "Builder.setStartBounds");
            hook(specBuilder, "setEndBounds", new Object[]{Rect.class}, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    log("boundsE", "endBounds=" + param.args[0] + " t=" + SystemClock.elapsedRealtime());
                }
            }, "Builder.setEndBounds");
        }

        Class<?> clickAnim = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleFloatHandleAnimationSpec$ClickToMiniMizeAnim", mCl);
        Class<?> txCls = XposedHelpers.findClassIfExists("android.view.SurfaceControl$Transaction", mCl);
        Class<?> cbCls = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floatwindow.FlexibleAnimationCallbackAdapter", mCl);
        if (clickAnim != null && txCls != null && cbCls != null) {
            hook(clickAnim, "callAnimationStart", new Object[]{txCls, cbCls}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    try {
                        Object spec = XposedHelpers.getObjectField(param.thisObject, "this$0");
                        if (spec == null) {
                            log("miniAnim", "this$0 null");
                            return;
                        }
                        Object snap = XposedHelpers.getObjectField(spec, "mSnapshotSurface");
                        Object task = XposedHelpers.getObjectField(spec, "mTaskSurface");
                        Object leash = XposedHelpers.getObjectField(spec, "mTaskAnimLeash");
                        Object mask = XposedHelpers.getObjectField(spec, "mMaskSurface");
                        Object parent = XposedHelpers.getObjectField(spec, "mOriginTaskParent");
                        Object holder = XposedHelpers.getObjectField(spec, "mLeashAnimSpec");
                        log("miniAnim", "snap=" + desc(snap) + " task=" + desc(task)
                                + " leash=" + desc(leash) + " mask=" + desc(mask)
                                + " parent=" + desc(parent) + " holder0=" + (holder != null)
                                + " t=" + SystemClock.elapsedRealtime());
                    } catch (Throwable t) {
                        log("miniAnimErr", "err=" + t);
                    }
                }
            }, "ClickToMiniMizeAnim.callAnimationStart");
        }
    }

    private void hookFreeWindowLayers() {
        Class<?> spec = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleFloatHandleAnimationSpec", mCl);
        Class<?> tx = XposedHelpers.findClassIfExists("android.view.SurfaceControl$Transaction", mCl);
        Class<?> cb = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floatwindow.FlexibleAnimationCallbackAdapter", mCl);
        if (spec == null || tx == null || cb == null) {
            XposedBridge.log(TAG + " freeLayers miss spec=" + (spec != null) + " tx=" + (tx != null) + " cb=" + (cb != null));
            return;
        }
        try {
            XposedHelpers.findAndHookMethod(spec, "defaultCallAnimationStart", tx, cb, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    Object self = param.thisObject;
                    if (self == null) return;
                    sFreeMask = fieldOf(self, "mMaskSurface");
                    sFreeLeash = fieldOf(self, "mTaskAnimLeash");
                    sFreeTask = fieldOf(self, "mTaskSurface");
                    sFreeIcon = fieldOf(self, "mIconSurface");
                    sFreeFrame = 0;
                    sFreeActive = sFreeMask != null;
                    StringBuilder sb = new StringBuilder("freeLayers");
                    try {
                        sb.append(" animType=").append(fieldOf(self, "mAnimationType"))
                                .append(" origType=").append(fieldOf(self, "mOriginalAnimType"))
                                .append(" start=").append(fieldOf(self, "mStartBounds"))
                                .append(" end=").append(fieldOf(self, "mEndBounds"))
                                .append(" fromCr=").append(fieldOf(self, "mFromCornerRadius"))
                                .append(" toCr=").append(fieldOf(self, "mToCornerRadius"))
                                .append(" taskScale=").append(fieldOf(self, "mTaskScale"))
                                .append(" taskW=").append(fieldOf(self, "mTaskBoundsWidth"))
                                .append(" taskH=").append(fieldOf(self, "mTaskBoundsHeight"));
                        Object color = fieldOf(self, "mMaskSurfaceColor");
                        sb.append(" maskColor=").append(color instanceof Integer
                                ? String.format("#%08X", (Integer) color) : String.valueOf(color));
                        Object h = fieldOf(self, "mLeashAnimSpec");
                        if (h != null) {
                            sb.append(" leash{alpha=").append(holder(h, "getAlpha"))
                                    .append(",cr=").append(holder(h, "getCornerRadius"))
                                    .append(",w=").append(holder(h, "getWinCropW"))
                                    .append(",h=").append(holder(h, "getWinCropH"))
                                    .append(",shadow=").append(holder(h, "getShadowRadius"))
                                    .append('}');
                        }
                        sb.append(" layers=[");
                        String[] names = {"mOriginTaskParent", "mTaskAnimLeash", "mTaskSurface",
                                "mSnapshotSurface", "mMaskSurface", "mIconSurface"};
                        for (int i = 0; i < names.length; i++) {
                            if (i > 0) sb.append("; ");
                            sb.append(names[i]).append('=').append(scDesc(fieldOf(self, names[i])));
                        }
                        sb.append(']');
                    } catch (Throwable t) {
                        sb.append(" detailErr=").append(t);
                    }
                    XposedBridge.log(TAG + " " + sb);
                    try {
                        int debugType = -1;
                        Class<?> dbg = XposedHelpers.findClassIfExists(
                                "com.android.server.wm.FlexibleWindowManagerDebugConfig", mCl);
                        if (dbg != null) {
                            java.lang.reflect.Field df = dbg.getDeclaredField("DEBUG_FLEXIBLE_TASK_CONER_TYPE");
                            df.setAccessible(true);
                            debugType = df.getInt(null);
                        }
                        XposedBridge.log(TAG + " freeDeepStart debugType=" + debugType
                                + " cropTaskH=" + fieldOf(self, "mIsCropTaskH")
                                + " mask=" + scDesc(sFreeMask) + "@" + Integer.toHexString(System.identityHashCode(sFreeMask))
                                + " leash=" + scDesc(sFreeLeash) + "@" + Integer.toHexString(System.identityHashCode(sFreeLeash))
                                + " maskLayerId=" + sMaskLayerId);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " freeDeepStart err=" + t);
                    }
                    scheduleSfDump(sMaskLayerId, "r1");
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " hooked freeLayers defaultCallAnimationStart");

            XposedHelpers.findAndHookMethod(spec, "defaultApplyAnimSpec", tx, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    if (!sFreeActive || param.thisObject == null) return;
                    int f = ++sFreeFrame;
                    if (!shouldLogFreeFrame(f)) return;
                    try {
                        XposedBridge.log(TAG + " " + freeDeepFrame(param.thisObject, f));
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " freeDeepFrame err=" + t);
                    }
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " hooked freeLayers defaultApplyAnimSpec");

            XposedHelpers.findAndHookMethod(spec, "defaultCallAnimationEnd", tx, cb, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    if (sFreeActive) {
                        XposedBridge.log(TAG + " freeDeepEnd frame=" + sFreeFrame
                                + " maskValid=" + scDesc(sFreeMask));
                    }
                }

                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    sFreeActive = false;
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " hooked freeLayers defaultCallAnimationEnd");
        } catch (Throwable t) {
            sHookedFail++;
            XposedBridge.log(TAG + " freeLayers hook FAILED: " + t);
        }
        hookFreeDeepTx(tx);
    }

    /** 抓正常动画帧里应下发给 mask 的圆角/crop/alpha 计算值（和官方方法同一套公式）。 */
    private static String freeDeepFrame(Object self, int frame) {
        StringBuilder sb = new StringBuilder("freeDeepFrame f=").append(frame);
        try {
            Object h = fieldOf(self, "mLeashAnimSpec");
            if (h == null) return sb.append(" leashSpec=null").toString();
            float w = num(holder(h, "getWinCropW"));
            float hh = num(holder(h, "getWinCropH"));
            float cr = num(holder(h, "getCornerRadius"));
            float alpha = num(holder(h, "getAlpha"));
            int tw = (int) num(fieldOf(self, "mTaskBoundsWidth"));
            int th = (int) num(fieldOf(self, "mTaskBoundsHeight"));
            boolean cropH = Boolean.TRUE.equals(fieldOf(self, "mIsCropTaskH"));
            float curScale = cropH ? (tw > 0 ? w / tw : 1f) : (th > 0 ? hh / th : 1f);
            int cropW;
            int cropHgt;
            if (!cropH) {
                cropHgt = th;
                cropW = Math.min((int) (w / curScale), tw);
            } else {
                cropW = tw;
                cropHgt = Math.min((int) (hh / curScale), th);
            }
            float maskCr = curScale != 0f ? cr / curScale : 0f;
            sb.append(" cropTaskH=").append(cropH)
                    .append(" curScale=").append(curScale)
                    .append(" crop=").append(cropW).append('x').append(cropHgt)
                    .append(" leashCr=").append(cr)
                    .append(" maskCr=").append(maskCr)
                    .append(" leashAlpha=").append(alpha)
                    .append(" maskAlpha=").append(1f - alpha)
                    .append(" xy=").append(holder(h, "getTransX")).append(',').append(holder(h, "getTransY"))
                    .append(" maskValid=").append(scDesc(sFreeMask));
        } catch (Throwable t) {
            sb.append(" err=").append(t);
        }
        return sb.toString();
    }

    private static boolean shouldLogFreeFrame(int f) {
        return f <= 5 || f % 15 == 0;
    }

    private static float num(Object o) {
        if (o instanceof Number) return ((Number) o).floatValue();
        try {
            return Float.parseFloat(String.valueOf(o));
        } catch (Throwable t) {
            return 0f;
        }
    }

    private static String freeLayerTag(Object sc) {
        if (sc == null) return null;
        if (sc == sFreeMask) return "mask";
        if (sc == sFreeLeash) return "leash";
        if (sc == sFreeTask) return "task";
        return null;
    }

    /**
     * 深层：抓真正下发到 mTaskAnimLeash / mMaskSurface 的 Transaction 调用。
     * C17 的圆角入口是 setCornerRadiusExt(SurfaceControl,float,float,int)，
     * 不是 setCornerRadius；wrapper 的 setSmoothCornerRadius 也要一起抓。
     */
    private void hookFreeDeepTx(Class<?> txCls) {
        try {
            Class<?> builder = XposedHelpers.findClassIfExists(
                    "android.view.SurfaceControl$Builder", mCl);
            if (builder != null) {
                java.util.Set<java.lang.reflect.Method> hs = XposedBridge.hookAllMethods(
                        builder, "build", new XC_MethodHook() {
                            @Override
                            protected void afterHookedMethod(MethodHookParam param) {
                                try {
                                    Object b = param.thisObject;
                                    String nm = String.valueOf(fieldOf(b, "mName"));
                                    if (!nm.startsWith("flexible.anim.mask#") && !nm.startsWith("animLeash#")) {
                                        return;
                                    }
                                    Object sc = param.getResult();
                                    int lid = layerId(sc);
                                    Object par = fieldOf(b, "mParent");
                                    int pid = layerId(par);
                                    if (nm.startsWith("flexible.anim.mask#")) {
                                        sMaskLayerId = lid;
                                    } else {
                                        sLeashLayerId = lid;
                                    }
                                    Object fl = fieldOf(b, "mFlags");
                                    String fh = fl instanceof Integer
                                            ? "0x" + Integer.toHexString((Integer) fl) : String.valueOf(fl);
                                    XposedBridge.log(TAG + " freeDeepBuild name=" + nm
                                            + " lid=" + lid
                                            + " flags=" + fh
                                            + " parent=" + scName(par) + "@" + pid
                                            + " w=" + fieldOf(b, "mWidth") + " h=" + fieldOf(b, "mHeight")
                                            + " fmt=" + fieldOf(b, "mFormat")
                                            + " meta=" + fieldOf(b, "mMetadata")
                                            + " callsite=" + fieldOf(b, "mCallsite"));
                                } catch (Throwable t) {
                                    XposedBridge.log(TAG + " freeDeepBuild err=" + t);
                                }
                            }
                        });
                if (!hs.isEmpty()) {
                    XposedBridge.log(TAG + " hooked freeDeep Builder.build x" + hs.size());
                }
            } else {
                XposedBridge.log(TAG + " freeDeep Builder class missing");
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " freeDeep Builder hook FAILED: " + t);
        }
        try {
            Class<?> util = XposedHelpers.findClassIfExists(
                    "com.android.server.wm.FlexibleWindowUtils", mCl);
            if (util != null) {
                final XC_MethodHook utilHook = new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!sFreeActive) return;
                        Object[] a = param.args;
                        if (a == null || a.length < 3) return;
                        String tag = freeLayerTag(a[1]);
                        if (tag == null || !shouldLogFreeFrame(sFreeFrame)) return;
                        XposedBridge.log(TAG + " freeDeepUtil f=" + sFreeFrame + " layer=" + tag
                                + " r=" + a[2] + " w=" + (a.length > 3 ? a[3] : "-")
                                + " sc=" + scDesc(a[1]));
                    }
                };
                java.util.Set<java.lang.reflect.Method> hs =
                        XposedBridge.hookAllMethods(util, "setSmoothCornerRadius", utilHook);
                XposedBridge.log(TAG + " hooked freeDeep util.setSmoothCornerRadius x" + hs.size());
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " freeDeep util hook FAILED: " + t);
        }

        try {
            Class<?> wrap = XposedHelpers.findClassIfExists(
                    "com.oplus.wrapper.view.SurfaceControl$Transaction", mCl);
            if (wrap != null) {
                final XC_MethodHook wrapHook = new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!sFreeActive) return;
                        Object[] a = param.args;
                        if (a == null || a.length < 4) return;
                        String tag = freeLayerTag(a[1]);
                        if (tag == null || !shouldLogFreeFrame(sFreeFrame)) return;
                        StringBuilder sb = new StringBuilder("freeDeepWrap f=").append(sFreeFrame)
                                .append(" layer=").append(tag).append(" args=");
                        for (int i = 2; i < a.length; i++) {
                            if (i > 2) sb.append(',');
                            sb.append(a[i]);
                        }
                        XposedBridge.log(TAG + " " + sb);
                    }
                };
                for (String m : new String[]{"setSmoothCornerRadius", "setCornerRadius"}) {
                    java.util.Set<java.lang.reflect.Method> hs =
                            XposedBridge.hookAllMethods(wrap, m, wrapHook);
                    if (!hs.isEmpty()) {
                        XposedBridge.log(TAG + " hooked freeDeep wrapper." + m + " x" + hs.size());
                    }
                }
            } else {
                XposedBridge.log(TAG + " freeDeep wrapper class missing");
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " freeDeep wrapper hook FAILED: " + t);
        }

        if (txCls == null) return;
        for (final String op : new String[]{"setCornerRadiusExt", "setSmoothCornerRadius", "setCornerRadius",
                "setWindowCrop", "setScale", "setAlpha", "setColor", "setLayer", "setPosition",
                "setShadowRadius", "setMetadata", "show", "hide"}) {
            try {
                XC_MethodHook h = new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!sFreeActive) return;
                        Object[] a = param.args;
                        if (a == null || a.length == 0) return;
                        String tag = freeLayerTag(a[0]);
                        if (tag == null || !shouldLogFreeFrame(sFreeFrame)) return;
                        StringBuilder sb = new StringBuilder("freeDeepTx f=").append(sFreeFrame)
                                .append(" ").append(op).append(" layer=").append(tag).append(" args=");
                        for (int i = 1; i < a.length; i++) {
                            if (i > 1) sb.append(',');
                            Object o = a[i];
                            sb.append(o instanceof float[] ? java.util.Arrays.toString((float[]) o) : String.valueOf(o));
                        }
                        XposedBridge.log(TAG + " " + sb);
                    }
                };
                java.util.Set<java.lang.reflect.Method> hs = XposedBridge.hookAllMethods(txCls, op, h);
                if (!hs.isEmpty()) {
                    XposedBridge.log(TAG + " hooked freeDeep tx." + op + " x" + hs.size());
                }
            } catch (Throwable t) {
                XposedBridge.log(TAG + " freeDeep tx." + op + " FAILED: " + t);
            }
        }
    }

    private static int layerId(Object sc) {
        if (sc == null) return -1;
        try {
            Object v = XposedHelpers.callMethod(sc, "getLayerId");
            if (v instanceof Integer) return (Integer) v;
        } catch (Throwable ignored) {
        }
        return -1;
    }

    /** 动画期间在后台抓两次 SurfaceFlinger 里 mask 层的实际状态，不阻塞动画线程。 */
    private static void scheduleSfDump(final int layerId, final String tag) {
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    Thread.sleep(120);
                    dumpSf(layerId, tag + "@120");
                    Thread.sleep(260);
                    dumpSf(layerId, tag + "@380");
                } catch (Throwable t) {
                    XposedBridge.log(TAG + " freeDeepSF thread err=" + t);
                }
            }
        }, "lively-sf-dump").start();
    }

    private static void dumpSf(int layerId, String tag) {
        long t0 = SystemClock.elapsedRealtime();
        java.io.File f = new java.io.File("/data/system/lively_sf_" + layerId + ".txt");
        StringBuilder sb = new StringBuilder();
        boolean found = false;
        try {
            Object sf = null;
            try {
                Class<?> sm = Class.forName("android.os.ServiceManager");
                sf = sm.getMethod("getService", String.class).invoke(null, "SurfaceFlinger");
            } catch (Throwable t) {
                XposedBridge.log(TAG + " freeDeepSF " + tag + " svcErr=" + t);
            }
            if (sf == null) {
                XposedBridge.log(TAG + " freeDeepSF " + tag + " SF_SERVICE_NULL");
                return;
            }
            java.io.FileOutputStream fos = new java.io.FileOutputStream(f);
            try {
                sf.getClass().getMethod("dump", java.io.FileDescriptor.class, String[].class)
                        .invoke(sf, fos.getFD(), new String[]{});
                fos.flush();
            } finally {
                try { fos.close(); } catch (Throwable ignored) { }
            }
            long dumpMs = SystemClock.elapsedRealtime() - t0;
            long size = f.length();
            java.io.BufferedReader br = new java.io.BufferedReader(
                    new java.io.InputStreamReader(new java.io.FileInputStream(f), "UTF-8"), 8192);
            boolean in = false;
            String line;
            while ((line = br.readLine()) != null) {
                boolean isLayer = line.contains("Layer 0x") || line.contains("Layer [");
                if (!in) {
                    if (isLayer && (line.contains("flexible.anim.mask") || line.contains("[" + layerId + "]"))) {
                        in = true;
                        found = true;
                        sb.append(line.trim());
                    }
                } else {
                    if (isLayer) break;
                    if (sb.length() > 1400) break;
                    if (sfKeep(line)) sb.append(" | ").append(line.trim());
                }
            }
            try { br.close(); } catch (Throwable ignored) { }
            XposedBridge.log(TAG + " freeDeepSF " + tag + " layerId=" + layerId
                    + " dumpMs=" + dumpMs + " size=" + size
                    + " ms=" + (SystemClock.elapsedRealtime() - t0)
                    + " " + (found ? sb.toString() : "NOT_FOUND"));
        } catch (Throwable t) {
            XposedBridge.log(TAG + " freeDeepSF " + tag + " err=" + t);
        } finally {
            try { if (f.exists()) f.delete(); } catch (Throwable ignored) { }
        }
    }

    private static boolean sfKeep(String s) {
        return s.contains("bounds=") || s.contains("croppedBufferSize")
                || s.contains("geomCrop") || s.contains("geomLayerBounds")
                || s.contains("shadowLength") || s.contains("blend=")
                || s.contains("color=") || s.contains("isVisible=")
                || s.contains("cornerRadius=") || s.contains("smoothCorner")
                || s.contains("corner radius") || s.contains("radius=")
                || s.contains("EffectLayer") || s.contains("fx=")
                || s.contains("parent") || s.contains(" z=") || s.contains("flags")
                || s.contains("isOpaque") || s.contains("ownerPid") || s.contains("frame=");
    }

    private static Object holder(Object h, String getter) {
        try {
            return XposedHelpers.callMethod(h, getter);
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String scDesc(Object sc) {
        if (sc == null) return "null";
        String n = scName(sc);
        String v;
        try {
            Object ok = XposedHelpers.callMethod(sc, "isValid");
            v = Boolean.TRUE.equals(ok) ? "ok" : "dead";
        } catch (Throwable t) {
            v = "?";
        }
        return n + "[" + v + "]";
    }

    private static String desc(Object sc) {
        if (sc == null) {
            return "null";
        }
        String s = String.valueOf(sc);
        try {
            Object v = XposedHelpers.callMethod(sc, "isValid");
            s = s + (Boolean.TRUE.equals(v) ? "[ok]" : "[dead]");
        } catch (Throwable t) {
            s = s + "[?]";
        }
        return s;
    }

    // ---------------- 菜单事件入口（点后台运行/最小化/关闭都在这里） ----------------

    private void hookTaskEvent() {
        Class<?> ftc = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleTaskController", mCl);
        if (ftc == null) {
            log("miss-event", "FlexibleTaskController missing");
            return;
        }
        hook(ftc, "notifyFlexibleTaskEvent", new Object[]{int.class, int.class, Bundle.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        int taskId = param.args.length > 0 && param.args[0] instanceof Integer
                                ? (Integer) param.args[0] : -1;
                        int event = param.args.length > 1 && param.args[1] instanceof Integer
                                ? (Integer) param.args[1] : -1;
                        log("event", "event=" + event + nameOf(event) + " task=" + taskId);
                    }
                }, "notifyFlexibleTaskEvent");
    }

    /** 官方事件码语义（取自 FlexibleTaskController.notifyFlexibleTaskEvent）。 */
    private static String nameOf(int event) {
        switch (event) {
            case 101:
            case 103:
                return "(updateCaption)";
            case 104:
                return "(hideMenu+captionVisible=false)";
            case 2001:
                return "(fullScreen/全屏)";
            case 2002:
                return "(minimize/最小化)";
            case 2003:
                return "(close/关闭)";
            case 2004:
                return "(exchange/换位)";
            case 2006:
                return "(livelyRun/后台运行)";
            case 2011:
                return "(menuShow)";
            case 2012:
                return "(menuHide)";
            case 2013:
            case 2014:
                return "(bottomBar)";
            default:
                return "";
        }
    }

    // ---------------- 退出策略入口 ----------------

    private void hookExit() {
        Class<?> back = XposedHelpers.findClassIfExists(
                "com.android.server.wm.ExitFlexibleTaskToBackStrategy", mCl);
        if (back != null) {
            hook(back, "handleEvent", new Object[]{}, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    log("toBack", "toBack.handleEvent ret=" + param.getResult());
                }
            }, "ToBackStrategy.handleEvent");
        }
        Class<?> flt = XposedHelpers.findClassIfExists(
                "com.android.server.wm.ExitFlexibleTaskToFloatStrategy", mCl);
        if (flt != null) {
            hook(flt, "handleEvent", new Object[]{}, new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    log("toFloat", "toFloat.handleEvent ret=" + param.getResult());
                }
            }, "ToFloatStrategy.handleEvent");
        }
    }

    // ---------------- 后台运行（静态卡→灵动卡）链路探针 ----------------

    private static final ConcurrentHashMap<String, Long> sBgLast = new ConcurrentHashMap<>();

    private static synchronized void bg(String key, String msg) {
        long now = SystemClock.elapsedRealtime();
        Long last = sBgLast.get(key);
        if (last != null && now - last < 200L) {
            return;
        }
        sBgLast.put(key, now);
        XposedBridge.log(TAG + " bgchain " + msg);
    }

    private static int tid(Object task) {
        if (task == null) {
            return -1;
        }
        try {
            return XposedHelpers.getIntField(task, "mTaskId");
        } catch (Throwable t) {
            return -1;
        }
    }

    private static String infoDesc(Object info) {
        if (info == null) {
            return "info=null";
        }
        try {
            int type = XposedHelpers.getIntField(info, "type");
            int id = XposedHelpers.getIntField(info, "taskId");
            Object state = XposedHelpers.callMethod(info, "getFlexibleTaskState");
            Object fti = XposedHelpers.getObjectField(info, "flexibleTaskInfo");
            Object lb = fti == null ? null : XposedHelpers.callMethod(fti, "getLaunchBounds");
            Object ob = fti == null ? null : XposedHelpers.callMethod(fti, "getOriginLaunchBounds");
            return "type=" + type + " task=" + id + " state=" + state + " lb=" + lb + " ob=" + ob;
        } catch (Throwable t) {
            return "info?(" + t + ")";
        }
    }

    private void hookBgRun() {
        Class<?> ctrl = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FloatHandleController", mCl);
        if (ctrl == null) {
            XposedBridge.log(TAG + " bgchain: FloatHandleController missing");
            return;
        }
        Class<?> opts = XposedHelpers.findClassIfExists("android.app.ActivityOptions", mCl);
        Class<?> taskCls = XposedHelpers.findClassIfExists("com.android.server.wm.Task", mCl);
        Class<?> infoCls = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleInfo", mCl);

        if (opts != null && taskCls != null) {
            hook(ctrl, "moveTaskToFront", new Object[]{opts, taskCls}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    try {
                        Object self = param.thisObject;
                        int id = tid(param.args[1]);
                        Object inFloat = XposedHelpers.callMethod(self, "isInFloatingList", id);
                        Object info = XposedHelpers.callMethod(self, "getFloatHandleInfo", id);
                        Object pend = XposedHelpers.getObjectField(self, "mPendingFloatHandleInfo");
                        bg("mtf", "MTF-ENTER task=" + id + " inFloat=" + inFloat
                                + " " + infoDesc(info) + " pending[" + infoDesc(pend) + "]");
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " bgchain mtf err=" + t);
                    }
                }

                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        Object self = param.thisObject;
                        int id = tid(param.args[1]);
                        Object info = XposedHelpers.callMethod(self, "getFloatHandleInfo", id);
                        Object pend = XposedHelpers.getObjectField(self, "mPendingFloatHandleInfo");
                        bg("mtf-out", "MTF-LEAVE task=" + id + " " + infoDesc(info)
                                + " pending[" + infoDesc(pend) + "]");
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " bgchain mtf-out err=" + t);
                    }
                }
            }, "FloatHandleController.moveTaskToFront");
        }

        if (infoCls != null) {
            hook(ctrl, "startActivityByFloatInfo", new Object[]{infoCls, String.class},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            bg("saf", "SAF-ENTER reason=" + param.args[1] + " " + infoDesc(param.args[0]));
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            bg("saf-out", "SAF-LEAVE " + infoDesc(param.args[0]));
                        }
                    }, "startActivityByFloatInfo");

            hook(ctrl, "processForPreLively", new Object[]{infoCls}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            bg("pre", "PRE-LIVELY-ENTER " + infoDesc(param.args[0]));
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            bg("pre-out", "PRE-LIVELY-LEAVE " + infoDesc(param.args[0]));
                        }
                    }, "processForPreLively");

            hook(ctrl, "changeToLively", new Object[]{infoCls, boolean.class}, new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            bg("ctl", "CHANGE-TO-LIVELY ret=" + param.getResult()
                                    + " " + infoDesc(param.args[0]));
                        }
                    }, "changeToLively");

            hook(ctrl, "addFloatHandle", new Object[]{infoCls, int.class}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            bg("add", "ADD-CARD flag=" + param.args[1] + " " + infoDesc(param.args[0]));
                        }
                    }, "addFloatHandle");

            hook(ctrl, "isStaticToLively", new Object[]{int.class}, new XC_MethodHook() {
                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            bg("isl" + param.args[0], "IS-STATIC-TO-LIVELY(" + param.args[0] + ")="
                                    + param.getResult());
                        }
                    }, "isStaticToLively");
        }

        if (taskCls != null) {
            hook(ctrl, "removeFloatHandle",
                    new Object[]{int.class, taskCls, boolean.class, int.class}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            bg("rm", "REMOVE-CARD task=" + param.args[0]
                                    + " finish=" + param.args[2] + " state=" + param.args[3]);
                        }
                    }, "removeFloatHandle");
        }

        hook(ctrl, "markChangeType", new Object[]{int.class}, new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        bg("mark", "MARK-CHANGE-TYPE task=" + param.args[0]);
                    }
                }, "markChangeType");

        Class<?> mgr = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", mCl);
        if (mgr != null) {
            hook(mgr, "onChangeStateClick", new Object[]{int.class}, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            bg("osc", "ON-CHANGE-STATE-CLICK task=" + param.args[0]);
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam param) {
                            bg("osc-out", "ON-CHANGE-STATE-CLICK task=" + param.args[0]
                                    + " ret=" + param.getResult());
                        }
                    }, "onChangeStateClick");
        }
    }

    // ---------------- SurfaceView 裁剪探针 ----------------

    /**
     * 盯 SurfaceControl.Transaction.setCrop：确认我们给卡片画面层设的 crop 到底有没有进来、
     * 设的是什么值，以及之后有没有别的调用者把它改回 null/别的矩形。
     * 只打与坞窗相关的层（名含 LivelyFloatHandleView 或 Task=），同 name+rect 只打一次。
     */
    // ---------------- 裁剪几何探针：滚动区/清除按钮/容器 ----------------

    private void hookClipGeo() {
        Class<?> sv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleView$MySurfaceView", mCl);
        if (sv == null) {
            XposedBridge.log(TAG + " clipgeo: MySurfaceView missing");
            return;
        }
        try {
            XposedBridge.hookAllMethods(sv, "adjustSurfaceControl", new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    try {
                        log("clipgeo", geo(param.thisObject));
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " clipgeo err=" + t);
                    }
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " hooked clipgeo adjustSurfaceControl");
        } catch (Throwable t) {
            sHookedFail++;
            XposedBridge.log(TAG + " clipgeo hook FAILED: " + t);
        }
    }

    // ---------------- 卡片图层探针：找出卡片外那圈直角灰是谁 ----------------

    /**
     * 卡片 SurfaceView 一共 3 个 SurfaceControl（mSurfaceControl / mBackgroundControl /
     * mBlastSurfaceControl），另外 WMS 侧还 reparent 进来一层 task 画面。这里做三件事：
     * 1) 打每次 SurfaceView.setCornerRadius，看半径到底有没有设上、设的是哪个层；
     * 2) 打所有针对 Background for 层 / LivelyFloatHandleView 层的 setColor、setAlpha、
     *    show、hide、setCornerRadius，看谁把背景层改回直角；
     * 3) 卡片出现后 dump 一遍 View 树（bounds + 背景 + clipToOutline + elevation），
     *    谁比卡片大一圈、谁是直角背景，一眼可见。
     */
    private void hookCardLayers() {
        Class<?> sv = XposedHelpers.findClassIfExists("android.view.SurfaceView", mCl);
        if (sv != null) {
            try {
                XposedBridge.hookAllMethods(sv, "setCornerRadius", new XC_MethodHook() {
                    @Override
                    protected void afterHookedMethod(MethodHookParam param) {
                        if (!FreeWindowHook.probeCaptureEnabled()) return;
                        try {
                            Object self = param.thisObject;
                            log("svcr", "svcr " + name(self)
                                    + " r=" + param.args[0]
                                    + " surf=" + scName(fieldOf(self, "mSurfaceControl"))
                                    + " bg=" + scName(fieldOf(self, "mBackgroundControl"))
                                    + " blast=" + scName(fieldOf(self, "mBlastSurfaceControl"))
                                    + " rt=" + fieldOf(self, "mRtDrivenClipping")
                                    + " cr=" + fieldOf(self, "mCornerRadius"));
                        } catch (Throwable t) {
                            XposedBridge.log(TAG + " svcr err=" + t);
                        }
                    }
                });
                sHookedOk++;
                XposedBridge.log(TAG + " hooked SurfaceView.setCornerRadius");
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " svcr hook FAILED: " + t);
            }
        }

        Class<?> tx = XposedHelpers.findClassIfExists("android.view.SurfaceControl$Transaction", mCl);
        if (tx != null) {
            for (final String m : new String[]{"setCornerRadius", "setColor", "setAlpha", "show", "hide"}) {
                try {
                    XposedBridge.hookAllMethods(tx, m, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            if (!FreeWindowHook.probeCaptureEnabled()) return;
                            Object[] a = param.args;
                            if (a == null || a.length == 0) return;
                            String n = scName(a[0]);
                            if (!n.contains("LivelyFloatHandleView") && !n.contains("Background for")) return;
                            StringBuilder sb = new StringBuilder("tx ").append(m).append(' ')
                                    .append(n).append(" args=");
                            for (int i = 1; i < a.length; i++) {
                                Object o = a[i];
                                if (i > 1) sb.append(',');
                                sb.append(o instanceof float[] ? java.util.Arrays.toString((float[]) o) : String.valueOf(o));
                            }
                            sb.append(caller());
                            log("tx|" + m + "|" + n + "|" + valueKey(a), sb.toString());
                        }
                    });
                    sHookedOk++;
                } catch (Throwable t) {
                    sHookedFail++;
                    XposedBridge.log(TAG + " tx " + m + " FAILED: " + t);
                }
            }
            XposedBridge.log(TAG + " hooked Transaction layer ops");
        }

        Class<?> msv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleView$MySurfaceView", mCl);
        if (msv == null) {
            XposedBridge.log(TAG + " vtree: MySurfaceView missing");
            return;
        }
        try {
            XposedBridge.hookAllMethods(msv, "onAttachedToWindow", new XC_MethodHook() {
                @Override
                protected void afterHookedMethod(MethodHookParam param) {
                    if (!FreeWindowHook.probeCaptureEnabled()) return;
                    final Object self = param.thisObject;
                    try {
                        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(new Runnable() {
                            @Override
                            public void run() {
                                try {
                                    android.view.View v = (android.view.View) self;
                                    XposedBridge.log(TAG + " vtree sv=" + name(v)
                                            + " " + v.getWidth() + "x" + v.getHeight()
                                            + " bg=" + bgOf(v)
                                            + " extCR=" + extCorner(v)
                                            + viewTree(v.getRootView(), 0, new int[]{0}, new StringBuilder()));
                                } catch (Throwable t) {
                                    XposedBridge.log(TAG + " vtree err=" + t);
                                }
                            }
                        }, 1000L);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " vtree post err=" + t);
                    }
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " hooked MySurfaceView.onAttachedToWindow (vtree)");
        } catch (Throwable t) {
            sHookedFail++;
            XposedBridge.log(TAG + " vtree hook FAILED: " + t);
        }
    }

    // ---------------- 灵动卡片任务层阴影/圆角探针（对比正常图层） ----------------

    private static volatile int sCardTaskId = -1;
    private static volatile String sCardTaskName = "-";
    private static volatile int sCardParentId = -1;
    private static volatile long sCardSfLastDump;
    private static volatile int sCardSfDumps;
    private static final ConcurrentHashMap<String, Long> sCardLast = new ConcurrentHashMap<>();

    private static synchronized void cardLog(String key, String msg) {
        long now = SystemClock.elapsedRealtime();
        Long last = sCardLast.get(key);
        if (last != null && now - last < 80L) {
            return;
        }
        sCardLast.put(key, now);
        XposedBridge.log(TAG + " cardshadow " + msg);
    }

    private static boolean stackHas(String needle) {
        for (StackTraceElement e : new Throwable().getStackTrace()) {
            if (e.getClassName().contains(needle)) return true;
        }
        return false;
    }

    private void hookCardShadow() {
        Class<?> tx = XposedHelpers.findClassIfExists("android.view.SurfaceControl$Transaction", mCl);
        if (tx == null) {
            XposedBridge.log(TAG + " cardshadow tx missing");
            return;
        }
        try {
            XposedBridge.hookAllMethods(tx, "reparent", new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) {
                    if (!FreeWindowHook.probeCaptureEnabled()) return;
                    try {
                        Object[] a = param.args;
                        if (a == null || a.length < 2 || a[0] == null) return;
                        if (!stackHas("LivelyFloatHandle")) return;
                        int cid = layerId(a[0]);
                        int pid = a[1] == null ? -1 : layerId(a[1]);
                        sCardTaskId = cid;
                        sCardTaskName = scName(a[0]);
                        sCardParentId = pid;
                        cardLog("reparent|" + cid, "reparent child=" + sCardTaskName + " id=" + cid
                                + " parent=" + (a[1] == null ? "null" : scName(a[1])) + " pid=" + pid
                                + caller());
                        scheduleCardSf("reparent", cid, 500);
                        scheduleCardSf("reparent", cid, 2500);
                    } catch (Throwable t) {
                        XposedBridge.log(TAG + " cardshadow reparent err=" + t);
                    }
                }
            });
            sHookedOk++;
            XposedBridge.log(TAG + " cardshadow hooked Transaction.reparent");
        } catch (Throwable t) {
            sHookedFail++;
            XposedBridge.log(TAG + " cardshadow reparent FAILED: " + t);
        }

        for (final String m : new String[]{"setShadowRadius", "setShadowParams", "setCornerRadius"}) {
            try {
                XposedBridge.hookAllMethods(tx, m, new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!FreeWindowHook.probeCaptureEnabled()) return;
                        try {
                            Object[] a = param.args;
                            if (a == null || a.length == 0 || a[0] == null) return;
                            int cid = layerId(a[0]);
                            if (sCardTaskId < 0 || cid != sCardTaskId) return;
                            StringBuilder sb = new StringBuilder(m).append(" id=").append(cid);
                            for (int i = 1; i < a.length; i++) {
                                Object o = a[i];
                                sb.append(' ').append(o instanceof float[] ? java.util.Arrays.toString((float[]) o) : String.valueOf(o));
                            }
                            String c = caller();
                            sb.append(c);
                            cardLog(m + "|" + cid + "|" + valueKey(a) + "|" + c, sb.toString());
                        } catch (Throwable t) {
                        }
                    }
                });
                sHookedOk++;
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " cardshadow " + m + " FAILED: " + t);
            }
        }
        XposedBridge.log(TAG + " cardshadow hooked layer shadow/corner tx ops");

        Class<?> ftc = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleTaskController", mCl);
        if (ftc != null) {
            try {
                XposedBridge.hookAllMethods(ftc, "updateShadowRadius", new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        if (!FreeWindowHook.probeCaptureEnabled()) return;
                        try {
                            Object[] a = param.args;
                            int tTask = a != null && a.length > 0 ? tid(a[0]) : -1;
                            StringBuilder sb = new StringBuilder("updateShadowRadius task=").append(tTask);
                            for (int i = 1; i < a.length; i++) {
                                sb.append(' ').append(a[i]);
                            }
                            sb.append(caller());
                            cardLog("usr|" + tTask + "|" + (a != null && a.length > 1 ? String.valueOf(a[1]) : "-"), sb.toString());
                            if (sCardTaskId >= 0 && tTask >= 0) {
                                scheduleCardSf("usr", sCardTaskId, 350);
                            }
                        } catch (Throwable t) {
                        }
                    }
                });
                sHookedOk++;
                XposedBridge.log(TAG + " cardshadow hooked FlexibleTaskController.updateShadowRadius");
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " cardshadow usr FAILED: " + t);
            }
        } else {
            XposedBridge.log(TAG + " cardshadow FlexibleTaskController missing");
        }
    }

    private static void scheduleCardSf(final String tag, final int taskId, final long delayMs) {
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    Thread.sleep(delayMs);
                    cardSfDump(tag + "@" + delayMs, taskId);
                } catch (Throwable t) {
                }
            }
        }, "lively-card-sf").start();
    }

    private static String cardSfTok(String tr, String key, int cap) {
        int i = tr.indexOf(key);
        if (i < 0) return null;
        String s = tr.substring(i);
        if ("shadowLength=".equals(key) || "composition=".equals(key)) {
            int sp = s.indexOf(' ', key.length());
            if (sp > 0) s = s.substring(0, sp);
        }
        if (s.length() > cap) s = s.substring(0, cap);
        return s;
    }

    private static String cardSfBounds(String tr) {
        String k = "bounds=[";
        if (tr.startsWith(k)) {
            // ok
        } else {
            int i = tr.indexOf(" " + k);
            if (i < 0) return null;
            tr = tr.substring(i + 1);
        }
        int e = tr.indexOf(']');
        return e > 0 ? tr.substring(0, e + 1) : null;
    }

    private static void cardSfAppend(StringBuilder cur, String tok) {
        if (tok == null || cur.length() > 820) return;
        if (cur.indexOf(tok) >= 0) return;
        if (cur.length() > 0) cur.append(' ');
        cur.append(tok);
    }

    private static void cardSfTake(int id, String head, String summary, int taskId,
                                   StringBuilder self, StringBuilder parent, int parentId,
                                   StringBuilder ref, int[] refCount) {
        if (id == taskId) {
            self.append("id=").append(id).append(" ").append(head).append(" :: ").append(summary);
        } else if (parentId >= 0 && id == parentId) {
            parent.append("id=").append(id).append(" ").append(head).append(" :: ").append(summary);
        } else if (refCount[0] < 2 && head.contains("Task=")) {
            ref.append("\n").append(TAG).append(" cardsf REF id=").append(id).append(" ").append(head)
                    .append(" :: ").append(summary);
            refCount[0]++;
        }
    }

    private static synchronized void cardSfDump(String tag, int taskId) {
        if (!FreeWindowHook.probeCaptureEnabled()) return;
        long now = SystemClock.elapsedRealtime();
        if (now - sCardSfLastDump < 300L || sCardSfDumps >= 80) return;
        sCardSfLastDump = now;
        sCardSfDumps++;
        java.io.File f = new java.io.File("/data/system/lively_cardsf.txt");
        try {
            Object sf = Class.forName("android.os.ServiceManager")
                    .getMethod("getService", String.class).invoke(null, "SurfaceFlinger");
            if (sf == null) {
                XposedBridge.log(TAG + " cardsf " + tag + " SF_NULL");
                return;
            }
            java.io.FileOutputStream fos = new java.io.FileOutputStream(f);
            try {
                sf.getClass().getMethod("dump", java.io.FileDescriptor.class, String[].class)
                        .invoke(sf, fos.getFD(), new String[]{});
                fos.flush();
            } finally {
                try { fos.close(); } catch (Throwable ignored) { }
            }
            java.io.BufferedReader br = new java.io.BufferedReader(
                    new java.io.InputStreamReader(new java.io.FileInputStream(f), "UTF-8"), 16384);
            StringBuilder self = new StringBuilder();
            StringBuilder parent = new StringBuilder();
            StringBuilder ref = new StringBuilder();
            int[] refCount = new int[]{0};
            int parentId = sCardParentId;
            String head = null;
            StringBuilder cur = null;
            int curId = -2;
            String line;
            while ((line = br.readLine()) != null) {
                String tr = line.trim();
                boolean isLayer = tr.startsWith("Layer [") || tr.startsWith("Layer 0x");
                if (isLayer) {
                    if (cur != null) {
                        cardSfTake(curId, head, cur.toString(), taskId, self, parent, parentId, ref, refCount);
                    }
                    int lb = tr.indexOf('[');
                    int rb = tr.indexOf(']');
                    curId = -2;
                    if (lb >= 0 && rb > lb) {
                        try { curId = Integer.parseInt(tr.substring(lb + 1, rb).trim()); } catch (Throwable ignored) { }
                        head = tr.substring(rb + 1).trim();
                    } else {
                        head = tr;
                    }
                    cur = new StringBuilder();
                    continue;
                }
                if (cur == null) continue;
                String tok;
                if ((tok = cardSfTok(tr, "shadowLength=", 40)) != null) cardSfAppend(cur, tok);
                if ((tok = cardSfTok(tr, "boxShadowSettings=", 90)) != null) cardSfAppend(cur, tok);
                if ((tok = cardSfTok(tr, "cornerRadius=", 150)) != null) cardSfAppend(cur, tok);
                if ((tok = cardSfTok(tr, "composition=", 80)) != null) cardSfAppend(cur, tok);
                if ((tok = cardSfBounds(tr)) != null) cardSfAppend(cur, tok);
                if ((tok = cardSfTok(tr, "isVisible=", 300)) != null) cardSfAppend(cur, tok);
            }
            if (cur != null) {
                cardSfTake(curId, head, cur.toString(), taskId, self, parent, parentId, ref, refCount);
            }
            try { br.close(); } catch (Throwable ignored) { }
            XposedBridge.log(TAG + " cardsf " + tag + " SELF "
                    + (self.length() == 0 ? "NOT_FOUND id=" + taskId : self.toString()));
            if (parent.length() > 0) {
                XposedBridge.log(TAG + " cardsf " + tag + " PARENT " + parent);
            }
            if (ref.length() > 0) {
                XposedBridge.log(TAG + " cardsf " + tag + ref);
            }
        } catch (Throwable t) {
            XposedBridge.log(TAG + " cardsf " + tag + " err=" + t);
        } finally {
            try { if (f.exists()) f.delete(); } catch (Throwable ignored) { }
        }
    }

    private static String name(Object o) {
        return o == null ? "null" : o.getClass().getSimpleName() + "@"
                + Integer.toHexString(System.identityHashCode(o));
    }

    private static String valueKey(Object[] a) {
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i < a.length; i++) {
            sb.append(a[i] instanceof float[] ? java.util.Arrays.toString((float[]) a[i]) : String.valueOf(a[i]));
        }
        return sb.toString();
    }

    private static String extCorner(Object view) {
        try {
            Object vr = android.view.View.class.getMethod("getViewRootImpl").invoke(view);
            if (vr == null) return "vrnull";
            Object wrapper = vr.getClass().getMethod("getWrapper").invoke(vr);
            Object ext = wrapper.getClass().getMethod("getExtImpl").invoke(wrapper);
            return String.valueOf(ext.getClass().getMethod("isShowSurfaceCornerRadius").invoke(ext));
        } catch (Throwable t) {
            return "err:" + t.getClass().getSimpleName();
        }
    }

    private static String viewTree(android.view.View v, int depth, int[] budget, StringBuilder sb) {
        if (v == null || budget[0] > 90) return sb.toString();
        budget[0]++;
        android.graphics.Rect r = screenRect(v);
        sb.append('\n').append(TAG).append("   ");
        for (int i = 0; i < depth; i++) sb.append("  ");
        sb.append(v.getClass().getSimpleName());
        int id = v.getId();
        if (id != 0) {
            String rn = null;
            try {
                rn = v.getResources().getResourceEntryName(id);
            } catch (Throwable ignored) {
            }
            sb.append('#').append(rn == null ? Integer.toHexString(id) : rn);
        }
        sb.append(' ').append(r.toShortString())
                .append(" vis=").append(v.getVisibility())
                .append(" a=").append(v.getAlpha())
                .append(" clip=").append(v.getClipToOutline())
                .append(" el=").append(v.getElevation())
                .append(" bg=").append(bgOf(v));
        if (v instanceof android.view.ViewGroup) {
            android.view.ViewGroup g = (android.view.ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) {
                viewTree(g.getChildAt(i), depth + 1, budget, sb);
            }
        }
        return sb.toString();
    }

    private static android.graphics.Rect screenRect(android.view.View v) {
        android.graphics.Rect r = new android.graphics.Rect();
        try {
            if (sBoundsOnScreen == null) {
                sBoundsOnScreen = android.view.View.class.getMethod("getBoundsOnScreen", android.graphics.Rect.class);
                sBoundsOnScreen.setAccessible(true);
            }
            sBoundsOnScreen.invoke(v, r);
        } catch (Throwable t) {
            v.getGlobalVisibleRect(r);
        }
        return r;
    }

    private static String bgOf(android.view.View v) {
        android.graphics.drawable.Drawable d = v.getBackground();
        if (d == null) return "-";
        String s = d.getClass().getSimpleName();
        if (d instanceof android.graphics.drawable.ColorDrawable) {
            try {
                s += ":0x" + Integer.toHexString(((android.graphics.drawable.ColorDrawable) d).getColor());
            } catch (Throwable ignored) {
            }
        }
        return s;
    }

    private static String geo(Object self) {
        Object lv = fieldOf(self, "this$0");
        return "cont=" + rectOf(lv, "mContainViewRect")
                + " surf=" + rectOf(self, "mSurfaceRect")
                + " rv=" + boundsOf(lv, "mRecyclerView")
                + " rvpad=" + padBottom(lv, "mRecyclerView")
                + " clr=" + boundsOf(lv, "mClear")
                + " rb=" + rectBottom(self, "mResultViewRect");
    }

    private static Object fieldOf(Object target, String name) {
        if (target == null) {
            return null;
        }
        for (Class<?> c = target.getClass(); c != null; c = c.getSuperclass()) {
            try {
                java.lang.reflect.Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f.get(target);
            } catch (NoSuchFieldException ignore) {
                // 继续往父类找
            } catch (Throwable t) {
                return null;
            }
        }
        return null;
    }

    private static String rectOf(Object holder, String name) {
        Object r = fieldOf(holder, name);
        return r instanceof Rect ? ((Rect) r).toShortString() : "null";
    }

    private static String rectBottom(Object holder, String name) {
        Object r = fieldOf(holder, name);
        return r instanceof Rect ? String.valueOf(((Rect) r).bottom) : "null";
    }

    private static java.lang.reflect.Method sBoundsOnScreen;

    private static String boundsOf(Object holder, String name) {
        Object v = fieldOf(holder, name);
        if (!(v instanceof android.view.View)) {
            return "null";
        }
        try {
            if (sBoundsOnScreen == null) {
                sBoundsOnScreen = android.view.View.class.getMethod("getBoundsOnScreen", Rect.class);
                sBoundsOnScreen.setAccessible(true);
            }
            Rect r = new Rect();
            sBoundsOnScreen.invoke(v, r);
            return r.toShortString();
        } catch (Throwable t) {
            return "err:" + t;
        }
    }

    private static String padBottom(Object holder, String name) {
        Object v = fieldOf(holder, name);
        return v instanceof android.view.View
                ? String.valueOf(((android.view.View) v).getPaddingBottom()) : "null";
    }

    private void hookCrop() {
        Class<?> tx = XposedHelpers.findClassIfExists("android.view.SurfaceControl$Transaction", mCl);
        if (tx == null) {
            XposedBridge.log(TAG + " crop probe: Transaction missing");
            return;
        }
        java.util.Set<java.lang.reflect.Method> hooked = XposedBridge.hookAllMethods(
                tx, "setCrop", new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        try {
                            Object[] a = param.args;
                            if (a == null || a.length == 0) return;
                            Object sc = a.length >= 2 ? a[0] : null;
                            Object rect = a.length >= 2 ? a[1] : a[0];
                            String name = scName(sc);
                            if (!name.contains("LivelyFloatHandleView") && !name.contains("Task=")) {
                                return;
                            }
                            String key = name + "|" + java.util.Arrays.toString(a);
                            if (sCropLogged > 600 || !sCropSeen.add(key)) return;
                            sCropLogged++;
                            XposedBridge.log(TAG + " PROBE setCrop overload=" + a.length
                                    + " sc=" + name + " args=" + argDump(a)
                                    + " caller=" + cropCaller());
                        } catch (Throwable t) {
                            XposedBridge.log(TAG + " PROBE setCrop err=" + t);
                        }
                    }
                });
        XposedBridge.log(TAG + " crop probe installed: " + (hooked == null ? -1 : hooked.size()));
    }

    private static String scName(Object sc) {
        if (sc == null) return "null";
        try {
            java.lang.reflect.Field f = XposedHelpers.findFieldIfExists(sc.getClass(), "mName");
            if (f != null) {
                f.setAccessible(true);
                Object v = f.get(sc);
                if (v != null) return String.valueOf(v);
            }
        } catch (Throwable ignored) {
        }
        return String.valueOf(sc);
    }

    /** 参数全量：类型 + 值，用于区分 setCrop(SC,Rect) 与 setCrop(SC,f,f,f,f)。 */
    private static String argDump(Object[] a) {
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < a.length; i++) {
            if (i > 0) sb.append(", ");
            Object o = a[i];
            if (o == null) {
                sb.append("null");
            } else if (i == 0 && !(o instanceof Number)) {
                sb.append("sc");
            } else {
                sb.append(o.getClass().getSimpleName()).append(':').append(o);
            }
        }
        return sb.append(']').toString();
    }

    /** 调用栈前几帧（跳过 xposed 自身），用来定位是谁每帧把 crop 覆盖掉。 */
    private static String cropCaller() {
        StringBuilder sb = new StringBuilder();
        int n = 0;
        for (StackTraceElement e : Thread.currentThread().getStackTrace()) {
            String cn = e.getClassName();
            if (cn.startsWith("java.lang.Thread") || cn.startsWith("io.github.")
                    || cn.startsWith("de.robv") || cn.contains("VMStack")
                    || cn.startsWith("android.view.SurfaceControl$Transaction")) {
                continue;
            }
            if (sb.length() > 0) sb.append(" | ");
            int dot = cn.lastIndexOf('.');
            sb.append(dot > 0 ? cn.substring(dot + 1) : cn)
                    .append('.').append(e.getMethodName()).append(':').append(e.getLineNumber());
            if (++n >= 14) break;
        }
        return sb.length() == 0 ? "-" : sb.toString();
    }

    // ---------------- 灰直角补丁命中探针（无条件打点，不走探针总开关门禁） ----------------

    private static final ConcurrentHashMap<String, Long> sGcLast = new ConcurrentHashMap<>();

    private static synchronized void gchit(String key, String msg) {
        long now = SystemClock.elapsedRealtime();
        Long last = sGcLast.get(key);
        if (last != null && now - last < 120L) {
            return;
        }
        sGcLast.put(key, now);
        XposedBridge.log(TAG + " gchit " + msg);
    }

    private void hookGrayHit() {
        Class<?> util = XposedHelpers.findClassIfExists("com.android.server.wm.FlexibleWindowUtils", mCl);
        if (util != null) {
            try {
                XposedBridge.hookAllMethods(util, "clearLivelyBoxShadow", new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        Object sc = param.args != null && param.args.length > 1 ? param.args[1] : null;
                        gchit("clear", "HIT clearLivelyBoxShadow sc=" + scName(sc) + caller());
                    }
                });
                sHookedOk++;
                XposedBridge.log(TAG + " gchit hooked FlexibleWindowUtils.clearLivelyBoxShadow");
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " gchit clear FAILED: " + t);
            }
            try {
                XposedBridge.hookAllMethods(util, "applyLivelyBoxShadow", new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        Object sc = param.args != null && param.args.length > 1 ? param.args[1] : null;
                        Object r = param.args != null && param.args.length > 2 ? param.args[2] : null;
                        gchit("apply", "HIT applyLivelyBoxShadow sc=" + scName(sc) + " r=" + r + caller());
                    }
                });
                sHookedOk++;
                XposedBridge.log(TAG + " gchit hooked FlexibleWindowUtils.applyLivelyBoxShadow");
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " gchit apply FAILED: " + t);
            }
        } else {
            XposedBridge.log(TAG + " gchit FlexibleWindowUtils missing");
        }

        Class<?> ad4 = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter$4", mCl);
        if (ad4 != null) {
            try {
                XposedBridge.hookAllMethods(ad4, "surfaceChanged", new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam param) {
                        Object[] a = param.args;
                        gchit("sufchg", "HIT adapter$4.surfaceChanged fmt=" + (a != null && a.length > 1 ? a[1] : "?")
                                + " w=" + (a != null && a.length > 2 ? a[2] : "?")
                                + " h=" + (a != null && a.length > 3 ? a[3] : "?") + caller());
                    }
                });
                sHookedOk++;
                XposedBridge.log(TAG + " gchit hooked adapter$4.surfaceChanged");
            } catch (Throwable t) {
                sHookedFail++;
                XposedBridge.log(TAG + " gchit surfaceChanged FAILED: " + t);
            }
        } else {
            XposedBridge.log(TAG + " gchit adapter$4 missing");
        }

        Class<?> lspec = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleLivelyFloatHandleAnimationSpec", mCl);
        if (lspec != null) {
            for (final String m : new String[]{"onAnimEnd", "onAnimEnd2", "onAnimStart", "onAnimStart2"}) {
                try {
                    XposedBridge.hookAllMethods(lspec, m, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            gchit("lspec|" + m, "HIT FlexibleLivelyFloatHandleAnimationSpec." + m + caller());
                        }
                    });
                    sHookedOk++;
                } catch (Throwable t) {
                    sHookedFail++;
                    XposedBridge.log(TAG + " gchit lspec " + m + " FAILED: " + t);
                }
            }
            XposedBridge.log(TAG + " gchit hooked FlexibleLivelyFloatHandleAnimationSpec");
        } else {
            XposedBridge.log(TAG + " gchit FlexibleLivelyFloatHandleAnimationSpec missing");
        }

        Class<?> fspec = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FlexibleFloatHandleAnimationSpec", mCl);
        if (fspec != null) {
            for (final String m : new String[]{"defaultCallAnimationEnd", "defaultApplyAnimSpec"}) {
                try {
                    XposedBridge.hookAllMethods(fspec, m, new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam param) {
                            gchit("fspec|" + m, "HIT FlexibleFloatHandleAnimationSpec." + m + caller());
                        }
                    });
                    sHookedOk++;
                } catch (Throwable t) {
                    sHookedFail++;
                }
            }
            XposedBridge.log(TAG + " gchit hooked FlexibleFloatHandleAnimationSpec");
        } else {
            XposedBridge.log(TAG + " gchit FlexibleFloatHandleAnimationSpec missing");
        }
    }

    // ---------------- 基础设施 ----------------

    private void hook(Class<?> clazz, String method, Object[] types, final XC_MethodHook cb, String label) {
        try {
            // 统一门禁：探针总开关关着时，回调一行都不执行（不反射、不打日志）。
            final XC_MethodHook gated = new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
                    if (!FreeWindowHook.probeCaptureEnabled()) return;
                    cb.beforeHookedMethod(param);
                }

                @Override
                protected void afterHookedMethod(MethodHookParam param) throws Throwable {
                    if (!FreeWindowHook.probeCaptureEnabled()) return;
                    cb.afterHookedMethod(param);
                }
            };
            Object[] params = new Object[types.length + 1];
            System.arraycopy(types, 0, params, 0, types.length);
            params[types.length] = gated;
            XposedHelpers.findAndHookMethod(clazz, method, params);
            sHookedOk++;
            XposedBridge.log(TAG + " hooked " + label);
        } catch (Throwable t) {
            sHookedFail++;
            XposedBridge.log(TAG + " hook " + label + " FAILED: " + t);
        }
    }

    private static synchronized void log(String key, String msg) {
        if (!FreeWindowHook.probeCaptureEnabled()) return;
        long now = SystemClock.elapsedRealtime();
        Long last = sLastLog.get(key);
        if (last != null && now - last < DEDUP_MS) {
            return;
        }
        sLastLog.put(key, now);
        if (now - sWindowStart > WINDOW_MS) {
            sWindowStart = now;
            sWindowCount = 0;
        }
        if (++sWindowCount > WINDOW_LIMIT) {
            if (sWindowCount == WINDOW_LIMIT + 1) {
                XposedBridge.log(TAG + " suppressed: > " + WINDOW_LIMIT + " logs/min");
            }
            return;
        }
        XposedBridge.log(TAG + " " + msg);
    }

// ---------------- 悬浮球显隐/透明度探针 ----------------

    private static final ConcurrentHashMap<String, Long> sBallLast = new ConcurrentHashMap<>();

    private static synchronized void ball(String key, String msg) {
        long now = SystemClock.elapsedRealtime();
        Long last = sBallLast.get(key);
        if (last != null && now - last < 200L) {
            return;
        }
        sBallLast.put(key, now);
        XposedBridge.log(TAG + " ballvis " + msg);
    }

    private static String caller() {
        try {
            StackTraceElement[] st = new Throwable().getStackTrace();
            StringBuilder sb = new StringBuilder(" <- ");
            int n = 0;
            for (int i = 1; i < st.length && n < 6; i++) {
                String full = st[i].getClassName();
                String mth = st[i].getMethodName();
                if (full.indexOf('.') < 0
                        || full.indexOf("LivelyProbeHook") >= 0
                        || full.indexOf("XC_MethodHook") >= 0
                        || full.indexOf("XposedBridge") >= 0
                        || full.indexOf("XposedHelpers") >= 0
                        || full.indexOf("java.lang.reflect") >= 0
                        || "intercept".equals(mth) || "proceed".equals(mth)
                        || "callback".equals(mth) || "invoke".equals(mth)) {
                    continue;
                }
                String cn = full;
                int dot = cn.lastIndexOf('.');
                if (dot > 0) {
                    cn = cn.substring(dot + 1);
                }
                sb.append(cn).append('.').append(st[i].getMethodName())
                        .append(':').append(st[i].getLineNumber()).append(" < ");
                n++;
            }
            return sb.toString();
        } catch (Throwable t) {
            return " <- ?";
        }
    }

    private void hookBallVis() {
        Class<?> fv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (fv == null) {
            XposedBridge.log(TAG + " ballvis: FloatHandleView missing");
            return;
        }
        Class<?> mgr = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleViewManager", mCl);
        Class<?> cbCls = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.SwitchModeAnimCallback", mCl);
        Class<?> infoCls = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleInfo", mCl);

        hook(fv, "setCurrentMode", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("scm" + p.args[0], "SET-MODE " + p.args[0] + " " + ballVisState(p.thisObject)
                        + caller());
            }
        }, "setCurrentMode");

        hook(fv, "setChangingToNextMode", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("sct" + p.args[0], "SET-NEXTMODE " + p.args[0] + " " + ballVisState(p.thisObject)
                        + caller());
            }
        }, "setChangingToNextMode");

        hook(fv, "setVisibility", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                Object o = p.thisObject;
                if (o == null) {
                    return;
                }
                if (!o.getClass().getName().startsWith("com.android.server.wm.floathandle")
                        && o != sBallContainer) {
                    return;
                }
                ball("vis" + p.args[0], "SET-VIS " + p.args[0] + " " + ballVisState(o) + caller());
            }
        }, "setVisibility");

        hook(fv, "setAlpha", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                Object o = p.thisObject;
                if (o == null) {
                    return;
                }
                if (!o.getClass().getName().startsWith("com.android.server.wm.floathandle")
                        && o != sBallContainer) {
                    return;
                }
                ball("alp" + p.args[0], "SET-ALPHA " + p.args[0] + " " + ballVisState(o) + caller());
            }
        }, "setAlpha");

        hook(fv, "checkAndUpdateVisibility", new Object[]{int.class, boolean.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("cuv" + p.args[0], "CHECK-VIS mode=" + p.args[0] + " force=" + p.args[1]
                        + " " + ballVisState(p.thisObject) + caller());
            }
        }, "checkAndUpdateVisibility");

        hook(fv, "computeAlphaByMode", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void afterHookedMethod(MethodHookParam p) {
                ball("cab" + p.args[0], "ALPHA-OF-MODE(" + p.args[0] + ")=" + p.getResult());
            }
        }, "computeAlphaByMode");

        hook(fv, "switchToNewMode", new Object[]{int.class, long.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("stn" + p.args[0], "SWITCH-NEW-MODE " + p.args[0] + " dur=" + p.args[1]
                        + " " + ballVisState(p.thisObject) + caller());
            }
        }, "switchToNewMode");

        hook(fv, "resetToFullMode", new Object[]{boolean.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("r2f", "FV-RESET-FULL anim=" + p.args[0] + " " + ballVisState(p.thisObject) + caller());
            }
        }, "resetToFullMode");

        if (cbCls != null) {
            hook(fv, "startSwitchModeAnimation", new Object[]{int.class, int.class, cbCls},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam p) {
                            ball("ssm" + p.args[1], "START-SWITCH-ANIM from=" + p.args[0]
                                    + " to=" + p.args[1] + " " + ballVisState(p.thisObject) + caller());
                        }
                    }, "startSwitchModeAnimation");

            hook(fv, "showFloatHandleViewWithAnim", new Object[]{int.class, cbCls},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam p) {
                            ball("shw" + p.args[0], "SHOW-WITH-ANIM mode=" + p.args[0]
                                    + " " + ballVisState(p.thisObject) + caller());
                        }

                        @Override
                        protected void afterHookedMethod(MethodHookParam p) {
                            ball("shw-out", "SHOW-WITH-ANIM done " + ballVisState(p.thisObject));
                        }
                    }, "showFloatHandleViewWithAnim");
        }

        if (mgr == null) {
            XposedBridge.log(TAG + " ballvis: FloatHandleViewManager missing");
            return;
        }

        hook(mgr, "setViewVisible", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ballContainer(p.thisObject);
                ball("mvis" + p.args[0], "MGR-SET-VISIBLE " + p.args[0] + caller());
            }
        }, "setViewVisible");

        hook(mgr, "hideFloatHandleView", new Object[0], new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("hide", "MGR-HIDE " + caller());
            }
        }, "hideFloatHandleView");

        hook(mgr, "showFloatHandleView", new Object[0], new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("show", "MGR-SHOW " + caller());
            }
        }, "showFloatHandleView");

        hook(mgr, "updateForDoubleIconReduceToHalf", new Object[0], new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("dbl", "MGR-DOUBLE-HALF " + caller());
            }
        }, "updateForDoubleIconReduceToHalf");

        hook(mgr, "resetToFullMode", new Object[]{boolean.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ball("mr2f", "MGR-RESET-FULL anim=" + p.args[0] + caller());
            }
        }, "resetToFullMode");

        if (infoCls != null) {
            hook(mgr, "updateForMultiIconReduce", new Object[]{int.class, infoCls},
                    new XC_MethodHook() {
                        @Override
                        protected void beforeHookedMethod(MethodHookParam p) {
                            ball("multi" + p.args[0], "MGR-MULTI-REDUCE flag=" + p.args[0]
                                    + " " + infoDesc(p.args[1]) + caller());
                        }
                    }, "updateForMultiIconReduce");
        }

        hook(mgr, "addView", new Object[0], new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ballContainer(p.thisObject);
                ball("addv", "MGR-ADD-VIEW " + caller());
            }
        }, "addView");
    }


// ---------------- 悬浮球位移探针 ----------------

    private static final ConcurrentHashMap<String, Long> sPosLast = new ConcurrentHashMap<>();

    private static synchronized void ballP(String key, String msg) {
        long now = SystemClock.elapsedRealtime();
        Long last = sPosLast.get(key);
        if (last != null && now - last < 200L) {
            return;
        }
        sPosLast.put(key, now);
        XposedBridge.log(TAG + " ballpos " + msg);
    }

    /** 球在屏幕上的实际落点、自身尺寸、以及 controller 认定的屏幕尺寸。 */
    /** 悬浮球容器 View 的实例引用，用来抓容器自身的位移/透明度（容器不在 floathandle 包里）。 */
    private static volatile Object sBallContainer;

    private static Object ballContainer(Object fvOrMgr) {
        try {
            Object t = fvOrMgr;
            if (t != null && t.getClass().getName().endsWith("FloatHandleViewManager")) {
                t = XposedHelpers.getObjectField(t, "mTarget");
            }
            if (t == null) {
                return null;
            }
            Object v = field(t, "mFloatHandleViewContainer");
            if (v == null) {
                v = XposedHelpers.callMethod(t, "getView");
            }
            if (v != null) {
                sBallContainer = v;
            }
            return v;
        } catch (Throwable x) {
            return null;
        }
    }

    private static String ballGeo(Object fv) {
        if (fv == null) {
            return "fv=null";
        }
        try {
            Object v = XposedHelpers.callMethod(fv, "getView");
            int[] loc = new int[2];
            XposedHelpers.callMethod(v, "getLocationOnScreen", loc);
            int w = (Integer) XposedHelpers.callMethod(v, "getWidth");
            int h = (Integer) XposedHelpers.callMethod(v, "getHeight");
            Object ctrl = XposedHelpers.getObjectField(fv, "mFloatHandleController");
            int sw = (Integer) XposedHelpers.callMethod(ctrl, "getScreenWidth");
            int sh = (Integer) XposedHelpers.callMethod(ctrl, "getScreenHeight");

            String where;
            if (loc[0] + w <= 0) {
                where = " OFF-LEFT";
            } else if (loc[0] >= sw) {
                where = " OFF-RIGHT";
            } else if (loc[1] + h <= 0) {
                where = " OFF-TOP";
            } else if (loc[1] >= sh) {
                where = " OFF-BOTTOM";
            } else {
                where = " ON-SCREEN";
            }
            return "at=(" + loc[0] + "," + loc[1] + ") size=" + w + "x" + h
                    + " screen=" + sw + "x" + sh + where;
        } catch (Throwable t) {
            return "geo?(" + t + ")";
        }
    }

    private void hookBallPos() {
        Class<?> fv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView", mCl);
        Class<?> mgr = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleViewManager", mCl);
        if (fv == null) {
            XposedBridge.log(TAG + " ballpos: FloatHandleView missing");
            return;
        }

        hook(fv, "updateCurrentPosition", new Object[]{float.class, float.class, int.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam p) {
                        ballP("ucp" + p.args[2], "UPDATE-POS x=" + p.args[0] + " y=" + p.args[1]
                                + " flag=" + p.args[2] + " | " + ballGeo(p.thisObject) + caller());
                    }
                }, "updateCurrentPosition");

        hook(fv, "onTouch", new Object[]{android.view.View.class, MotionEvent.class},
                new XC_MethodHook() {
                    @Override
                    protected void beforeHookedMethod(MethodHookParam p) {
                        MotionEvent ev = (MotionEvent) p.args[1];
                        if (ev == null || ev.getActionMasked() == MotionEvent.ACTION_OUTSIDE) {
                            return;
                        }
                        if (ev.getRawX() == 0.0f && ev.getRawY() == 0.0f) {
                            return;
                        }
                        ballP("touch" + ev.getActionMasked(), "TOUCH raw=(" + ev.getRawX()
                                + "," + ev.getRawY() + ") local=(" + ev.getX() + "," + ev.getY()
                                + ") act=" + ev.getActionMasked() + " | "
                                + ballGeo(p.thisObject) + caller());
                    }
                }, "onTouch");

        if (mgr == null) {
            XposedBridge.log(TAG + " ballpos: FloatHandleViewManager missing");
            return;
        }

        hook(mgr, "getFloatHandleViewPoint", new Object[0], new XC_MethodHook() {
            @Override
            protected void afterHookedMethod(MethodHookParam p) {
                ballP("pt", "VIEW-POINT ret=" + p.getResult() + caller());
            }
        }, "getFloatHandleViewPoint");

        hook(mgr, "getCurrentViewRect", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void afterHookedMethod(MethodHookParam p) {
                ballP("rect" + p.args[0], "VIEW-RECT(" + p.args[0] + ") ret=" + p.getResult() + caller());
            }
        }, "getCurrentViewRect");

        hook(mgr, "updateView", new Object[0], new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ballP("upd", "MGR-UPDATE-VIEW " + caller());
            }
        }, "updateView");

        hook(mgr, "setIconSide", new Object[]{int.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                ballP("side" + p.args[0], "SET-ICON-SIDE " + p.args[0] + caller());
            }
        }, "setIconSide");
    }


    // ---------------- 悬浮球容器位移探针 ----------------

    private void hookBallMove() {
        Class<?> viewCls = android.view.View.class;
        hook(viewCls, "setTranslationX", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                if (p.thisObject == null || p.thisObject != sBallContainer) {
                    return;
                }
                ballP("ctx", "CONT-TRANS-X " + p.args[0] + " | "
                        + ballVisState(p.thisObject) + caller());
            }
        }, "viewSetTranslationX");

        hook(viewCls, "setTranslationY", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                if (p.thisObject == null || p.thisObject != sBallContainer) {
                    return;
                }
                ballP("cty", "CONT-TRANS-Y " + p.args[0] + " | "
                        + ballVisState(p.thisObject) + caller());
            }
        }, "viewSetTranslationY");

        hook(viewCls, "setX", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                if (p.thisObject == null || p.thisObject != sBallContainer) {
                    return;
                }
                ballP("cx", "CONT-X " + p.args[0] + " | "
                        + ballVisState(p.thisObject) + caller());
            }
        }, "viewSetX");

        hook(viewCls, "setY", new Object[]{float.class}, new XC_MethodHook() {
            @Override
            protected void beforeHookedMethod(MethodHookParam p) {
                if (p.thisObject == null || p.thisObject != sBallContainer) {
                    return;
                }
                ballP("cy", "CONT-Y " + p.args[0] + " | "
                        + ballVisState(p.thisObject) + caller());
            }
        }, "viewSetY");
    }


    // ---------------- 球显隐总开关探针 ----------------

    private void hookSpecMode() {
        Class<?> ctrl = XposedHelpers.findClassIfExists(
                "com.android.server.wm.FloatHandleController", mCl);
        Class<?> fv = XposedHelpers.findClassIfExists(
                "com.android.server.wm.floathandle.FloatHandleView", mCl);
        if (ctrl != null) {
            hook(ctrl, "updateFloatHandleInSpecMode", new Object[0], new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam p) {
                    String st = "child=" + bField(p.thisObject, "mInChildMode")
                            + " zen=" + bField(p.thisObject, "mInZenMode")
                            + " front=" + bField(p.thisObject, "mIsPackageShowOnFront");
                    ball("spec", "SPEC-MODE " + st + caller());
                }
            }, "updateFloatHandleInSpecMode");
        }
        if (fv != null) {
            hook(fv, "setForceHidden", new Object[]{boolean.class}, new XC_MethodHook() {
                @Override
                protected void beforeHookedMethod(MethodHookParam p) {
                    ball("fh" + p.args[0], "SET-FORCE-HIDDEN " + p.args[0] + caller());
                }
            }, "setForceHidden");
        }
    }

}
