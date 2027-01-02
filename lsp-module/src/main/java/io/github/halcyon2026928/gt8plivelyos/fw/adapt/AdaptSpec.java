package io.github.halcyon2026928.gt8plivelyos.fw.adapt;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * 灵动窗口适配清单：模块实际依赖的类、接口、方法和字段。
 * 扫描两个 payload jar 时据此判断是否命中；缺失时再在同一 jar 内找混淆候选。
 */
public final class AdaptSpec {

    public static final int KIND_CLASS = 0;
    public static final int KIND_METHOD = 1;
    public static final int KIND_FIELD = 2;

    public static final class Check {
        public final int kind;
        public final String feature;
        public final String className;
        public final String member;
        public final String expect;
        public final String anchor;
        public final boolean required;
        public final boolean expectInterface;

        Check(int kind, String feature, String className, String member, String expect,
              String anchor, boolean required, boolean expectInterface) {
            this.kind = kind;
            this.feature = feature;
            this.className = className;
            this.member = member;
            this.expect = expect;
            this.anchor = anchor;
            this.required = required;
            this.expectInterface = expectInterface;
        }
    }

    private static final List<Check> CHECKS = new ArrayList<>();

    private AdaptSpec() {
    }

    public static List<Check> checks() {
        return Collections.unmodifiableList(CHECKS);
    }

    private static void cls(String feature, String name, String anchor, boolean required) {
        CHECKS.add(new Check(KIND_CLASS, feature, name, null, null, anchor, required, false));
    }

    private static void iface(String feature, String name, String anchor, boolean required) {
        CHECKS.add(new Check(KIND_CLASS, feature, name, null, null, anchor, required, true));
    }

    private static void m(String feature, String cls, String method, String proto, String anchor) {
        CHECKS.add(new Check(KIND_METHOD, feature, cls, method, proto, anchor, true, false));
    }

    private static void m(String feature, String cls, String method) {
        m(feature, cls, method, "", method);
    }

    private static void f(String feature, String cls, String field, String type) {
        CHECKS.add(new Check(KIND_FIELD, feature, cls, field, type, field, false, false));
    }

    static {
        // ---------- 核心类 / 接口 ----------
        cls("悬浮球视图", "com.android.server.wm.floathandle.FloatHandleView", "FloatHandleView", true);
        cls("悬浮球视图管理器", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "FloatHandleViewManager", true);
        cls("悬浮球控制器", "com.android.server.wm.FloatHandleController", "FloatHandleController", true);
        cls("灵动坞悬浮球管理器", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager",
                "LivelyFloatHandleViewManager", true);
        cls("灵动坞悬浮球视图", "com.android.server.wm.floathandle.LivelyFloatHandleView",
                "LivelyFloatHandleView", true);
        cls("灵动坞卡片构建器", "com.android.server.wm.floathandle.LivelyUi", "LivelyUi", true);
        cls("灵动坞资源封装", "com.android.server.wm.floathandle.LivelyRes", "LivelyRes", true);
        cls("灵动窗口通知助手", "com.android.server.wm.floathandle.LivelyNotificationHelper",
                "LivelyNotificationHelper", true);
        cls("悬浮球信息模型", "com.android.server.wm.floathandle.FloatHandleInfo", "FloatHandleInfo", true);
        cls("灵动默认策略", "com.android.server.wm.floathandle.LivelyDefaultStatePolicy",
                "LivelyDefaultStatePolicy", true);
        cls("灵动坞超时策略", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager$TimeOutPolicy",
                "TimeOutPolicy", true);
        cls("灵动配置守卫", "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper",
                "OplusLivelyFloatConfigHelper", true);
        iface("切换模式动画回调", "com.android.server.wm.floathandle.SwitchModeAnimCallback",
                "SwitchModeAnimCallback", true);
        iface("悬浮球基础接口", "com.android.server.wm.floathandle.IView", "IView", true);
        cls("灵动窗口通用工具", "com.android.server.wm.FlexibleWindowUtils", "isSupportLivelyUI", true);
        cls("悬浮球动画规格", "com.android.server.wm.FlexibleFloatHandleAnimationSpec",
                "defaultCallAnimationEnd", true);
        cls("自由小窗标题栏", "com.android.server.wm.FlexibleTaskCaptionView",
                "initCaptionView", true);
        cls("自由小窗标题视图", "com.android.server.wm.FlexibleCaptionView",
                "updateFlexibleTaskCaptionVisible", true);
        cls("自由小窗任务控制器", "com.android.server.wm.FlexibleTaskController",
                "notifyFlexibleTaskEvent", true);
        cls("自由小窗动画助手", "com.android.server.wm.FlexibleTaskAnimationHelper",
                "hideFlexibleCaptionView", true);
        cls("退小窗到后台策略", "com.android.server.wm.ExitFlexibleTaskToFloatStrategy",
                "setStartBounds", true);
        cls("缩放设置观察者", "com.android.server.wm.OplusZoomSettingsObserver",
                "getLivelyRunEnable", true);
        f("后台运行数量上限字段", "com.android.server.wm.FloatHandleController", "LIMIT_FLOAT_NUM", "");

        // ---------- 悬浮球点击 / 拖动 / 动画 ----------
        m("悬浮球单击门限", "com.android.server.wm.floathandle.FloatHandleView", "onSingleTapUp");
        m("悬浮球快速滑动", "com.android.server.wm.floathandle.FloatHandleView", "onFling");
        m("悬浮球动画切换", "com.android.server.wm.floathandle.FloatHandleView", "animateToNewMode");
        m("悬浮球显隐检查", "com.android.server.wm.floathandle.FloatHandleView", "checkAndUpdateVisibility");
        m("悬浮球增加视图", "com.android.server.wm.floathandle.FloatHandleView", "updateViewForIncrease");
        m("悬浮球位置更新", "com.android.server.wm.floathandle.FloatHandleView", "updateCurrentPosition");
        m("悬浮球状态初始化", "com.android.server.wm.floathandle.FloatHandleView", "initState");
        m("悬浮球模式透明度计算", "com.android.server.wm.floathandle.FloatHandleView", "computeAlphaByMode");
        m("悬浮球切模式", "com.android.server.wm.floathandle.FloatHandleView", "switchToNewMode");
        m("悬浮球恢复全显", "com.android.server.wm.floathandle.FloatHandleView", "resetToFullMode");
        m("悬浮球切换模式动画", "com.android.server.wm.floathandle.FloatHandleView", "startSwitchModeAnimation");
        m("悬浮球带光效显示", "com.android.server.wm.floathandle.FloatHandleView", "showFloatHandleViewWithAnim");
        m("悬浮球当前模式设置", "com.android.server.wm.floathandle.FloatHandleView", "setCurrentMode");
        m("悬浮球下一模式设置", "com.android.server.wm.floathandle.FloatHandleView", "setChangingToNextMode");
        m("悬浮球强制隐藏", "com.android.server.wm.floathandle.FloatHandleView", "setForceHidden");
        m("悬浮球切全模式", "com.android.server.wm.floathandle.FloatHandleView", "switchToFullMode");
        m("悬浮球全亮转半隐", "com.android.server.wm.floathandle.FloatHandleView", "postFullToHalfAnimMsg");
        m("悬浮球触摸事件", "com.android.server.wm.floathandle.FloatHandleView", "onTouch");

        // ---------- 悬浮球管理器 ----------
        m("悬浮球单击打开灵动坞", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "onFloatHandleViewSingleTapUp");
        m("悬浮球隐藏", "com.android.server.wm.floathandle.FloatHandleViewManager", "hideFloatHandleView");
        m("悬浮球显示", "com.android.server.wm.floathandle.FloatHandleViewManager", "showFloatHandleView");
        m("管理器切全模式", "com.android.server.wm.floathandle.FloatHandleViewManager", "switchToFullMode");
        m("管理器设置可见", "com.android.server.wm.floathandle.FloatHandleViewManager", "setViewVisible");
        m("管理器双图标半隐", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "updateForDoubleIconReduceToHalf");
        m("管理器恢复全显", "com.android.server.wm.floathandle.FloatHandleViewManager", "resetToFullMode");
        m("管理器多图标缩减", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "updateForMultiIconReduce");
        m("管理器添加视图", "com.android.server.wm.floathandle.FloatHandleViewManager", "addView");
        m("管理器取视图坐标", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "getFloatHandleViewPoint");
        m("管理器取当前区域", "com.android.server.wm.floathandle.FloatHandleViewManager",
                "getCurrentViewRect");
        m("管理器更新视图", "com.android.server.wm.floathandle.FloatHandleViewManager", "updateView");
        m("管理器设置图标侧边", "com.android.server.wm.floathandle.FloatHandleViewManager", "setIconSide");

        // ---------- 灵动坞管理器 ----------
        m("灵动坞显示", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", "showView");
        m("灵动坞隐藏", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", "hideView");
        m("灵动坞清空", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", "clearAll");
        m("灵动坞状态点击", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager",
                "onChangeStateClick");
        m("灵动坞门限判断", "com.android.server.wm.floathandle.LivelyFloatHandleViewManager", "isHide");

        // ---------- FloatHandleController ----------
        m("控制器单例", "com.android.server.wm.FloatHandleController", "getInstance");
        m("控制器信息列表", "com.android.server.wm.FloatHandleController", "getFloatHandleInfoList");
        m("控制器灵动数量", "com.android.server.wm.FloatHandleController", "getLivelySize");
        m("控制器灵动列表", "com.android.server.wm.FloatHandleController", "getLivelyList");
        m("控制器支持灵动判断", "com.android.server.wm.FloatHandleController", "isSupporLively");
        m("控制器支持灵动提示", "com.android.server.wm.FloatHandleController", "isSupporLivelyWithToast");
        m("控制器灵动上限判断", "com.android.server.wm.FloatHandleController",
                "checkLivelySizeMaybeChangeToStatic");
        m("控制器后台运行上限", "com.android.server.wm.FloatHandleController", "getLimitMaxFloatNum");
        m("控制器退出灵动", "com.android.server.wm.FloatHandleController", "exitLively");
        m("控制器任务前置", "com.android.server.wm.FloatHandleController", "moveTaskToFront");
        m("控制器按悬浮信息启动", "com.android.server.wm.FloatHandleController",
                "startActivityByFloatInfo");
        m("控制器预灵动处理", "com.android.server.wm.FloatHandleController", "processForPreLively");
        m("控制器转为灵动", "com.android.server.wm.FloatHandleController", "changeToLively");
        m("控制器添加悬浮球", "com.android.server.wm.FloatHandleController", "addFloatHandle");
        m("控制器静态转灵动", "com.android.server.wm.FloatHandleController", "isStaticToLively");
        m("控制器移除悬浮球", "com.android.server.wm.FloatHandleController", "removeFloatHandle");
        m("控制器标记变更类型", "com.android.server.wm.FloatHandleController", "markChangeType");

        // ---------- 灵动卡片 / 资源 / 通知 / 配置 ----------
        m("灵动卡片构建", "com.android.server.wm.floathandle.LivelyUi", "card");
        m("灵动卡片夜间判断", "com.android.server.wm.floathandle.LivelyUi", "isNight");
        m("灵动资源获取", "com.android.server.wm.floathandle.LivelyRes", "res");
        m("灵动通知发送", "com.android.server.wm.floathandle.LivelyNotificationHelper", "sendNotification");
        m("包名不支持判断", "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper",
                "isUnLivelyPackage");
        m("Activity不支持判断", "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper",
                "isUnLivelyWithActivity");
        m("组件不支持判断", "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper",
                "isUnLivelyWithComponentName");
        m("灵动总开关判断", "com.android.server.wm.floathandle.OplusLivelyFloatConfigHelper",
                "getLivelyEnable");
        m("默认策略判断", "com.android.server.wm.floathandle.LivelyDefaultStatePolicy", "needDefaultRun");

        // ---------- 自由小窗标题栏 / 动画 / 任务 ----------
        m("标题栏初始化", "com.android.server.wm.FlexibleTaskCaptionView", "initCaptionView");
        m("标题显隐更新", "com.android.server.wm.FlexibleCaptionView",
                "updateFlexibleTaskCaptionVisible");
        m("三按钮显隐更新", "com.android.server.wm.FlexibleCaptionView",
                "updateThreeButtonVisibility");
        m("标题触摸区域更新", "com.android.server.wm.FlexibleCaptionView", "updateTouchableRegion");
        m("标题单击事件", "com.android.server.wm.FlexibleCaptionView", "onSingleTapUp");
        m("任务标题显隐调度", "com.android.server.wm.FlexibleTaskController",
                "updateFlexibleTaskCaptionVisibleIfNeed");
        m("任务事件通知", "com.android.server.wm.FlexibleTaskController", "notifyFlexibleTaskEvent");
        m("动画隐藏标题", "com.android.server.wm.FlexibleTaskAnimationHelper", "hideFlexibleCaptionView");
        m("退后台策略起点", "com.android.server.wm.ExitFlexibleTaskToFloatStrategy", "setStartBounds");
        m("动画终点设置", "com.android.server.wm.FlexibleFloatHandleAnimationSpec$Builder", "setEndBounds");
        m("灵动窗口工具判断", "com.android.server.wm.FlexibleWindowUtils", "isSupportLivelyUI");
        m("缩放观察者单例", "com.android.server.wm.OplusZoomSettingsObserver", "getInstance");
        m("灵动运行开关", "com.android.server.wm.OplusZoomSettingsObserver", "getLivelyRunEnable");
        m("动画默认开始", "com.android.server.wm.FlexibleFloatHandleAnimationSpec",
                "defaultCallAnimationStart");
        m("动画默认应用", "com.android.server.wm.FlexibleFloatHandleAnimationSpec",
                "defaultApplyAnimSpec");
        m("动画默认结束", "com.android.server.wm.FlexibleFloatHandleAnimationSpec",
                "defaultCallAnimationEnd");
    }
}
