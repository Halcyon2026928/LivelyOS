#!/system/bin/sh
# KernelSU 安装阶段钩子：刷模块时把 LSPosed 入口 APK 装上，
# 不必等重启后由 service.sh 补装（LSPosed 管理器打开即可看到模块）。
#
# 装不装按 versionCode 判断：
#   未安装            -> 装
#   已装且比模块旧     -> 覆盖安装
#   已装且同版或更新   -> 跳过，不降级
# 这样刷入本模块不会把手机上更新的 LSP 版本顶回内置旧版，
# LSP 与 KSU 各自独立更新，互不影响。
# 模块侧版本号取 module.prop 的 versionCode（本项目 KSU 与 LSP 版号同步）。

MODPATH=${MODPATH:-${0%/*}}

ui_print() { echo "$1"; }

APK="$MODPATH/payload/livelyport_rmx3820.apk"
PKG=io.github.halcyon2026928.livelyos
OLD_PKG=com.livelyport.rmx3820

if [ ! -f "$APK" ]; then
    ui_print "- 未找到入口 APK，跳过"
    exit 0
fi

if pm list packages 2>/dev/null | grep -q "^package:$OLD_PKG$"; then
    ui_print "- 卸载旧包名入口 APK"
    pm uninstall "$OLD_PKG" >/dev/null 2>&1
fi

MOD_VC=$(sed -n 's/^versionCode=\([0-9]*\).*/\1/p' "$MODPATH/module.prop" 2>/dev/null | head -n 1)
CUR_PATH=$(pm path "$PKG" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
CUR_VC=""
if [ -n "$CUR_PATH" ]; then
    CUR_VC=$(dumpsys package "$PKG" 2>/dev/null | sed -n 's/.*versionCode=\([0-9]*\).*/\1/p' | head -n 1)
    if [ -n "$CUR_VC" ] && [ -n "$MOD_VC" ] && [ "$CUR_VC" -lt "$MOD_VC" ]; then
        ui_print "- 已装版本较旧（versionCode $CUR_VC < 模块 $MOD_VC），覆盖安装"
    else
        ui_print "- 入口 APK 已安装（versionCode=${CUR_VC:-未知}，模块 ${MOD_VC:-未知}），跳过不覆盖"
        exit 0
    fi
else
    ui_print "- 入口 APK 未安装，首次安装"
fi

if pm install -r -d --user 0 "$APK"; then
    ui_print "- 入口 APK 安装成功（无需重启即可在 LSPosed 管理器看到）"
    ui_print "- 首次安装：请先在 LSPosed 管理器里打开本模块一次，再重启手机"
else
    ui_print "! 入口 APK 安装失败，重启后 service.sh 会再试一次"
fi
