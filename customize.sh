#!/system/bin/sh
# KernelSU 安装阶段钩子：刷模块时把 LSPosed 入口 APK 装上，
# 不必等重启后由 service.sh 补装（LSPosed 管理器打开即可看到模块）。
#
# 判断规则：
#   未安装                       -> 装
#   已装 versionCode 比模块高      -> 跳过（不降级）
#   已装内容与模块 APK 完全一致     -> 跳过
#   其余（同版但内容更新、或加装较旧）-> 覆盖安装
# 本项目版本号长期固定 5.0.3/503，只靠 versionCode 分不出新旧，
# 所以同版时用 md5 做最终判据：刷模块即把模块里的 LSP 同步到手机上。
# 模块侧版本号取 module.prop 的 versionCode（KSU 与 LSP 版号同步）。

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
NEW_MD5=$(md5sum "$APK" 2>/dev/null | cut -d' ' -f1)
CUR_PATH=$(pm path "$PKG" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
CUR_VC=""
CUR_MD5=""
if [ -n "$CUR_PATH" ]; then
    CUR_VC=$(dumpsys package "$PKG" 2>/dev/null | sed -n 's/.*versionCode=\([0-9]*\).*/\1/p' | head -n 1)
    [ -f "$CUR_PATH" ] && CUR_MD5=$(md5sum "$CUR_PATH" 2>/dev/null | cut -d' ' -f1)
    if [ -n "$CUR_VC" ] && [ -n "$MOD_VC" ] && [ "$CUR_VC" -gt "$MOD_VC" ]; then
        ui_print "- 已装版本比模块新（versionCode $CUR_VC > $MOD_VC），跳过不降级"
        exit 0
    fi
    if [ -n "$NEW_MD5" ] && [ "$CUR_MD5" = "$NEW_MD5" ]; then
        ui_print "- 入口 APK 与模块内容一致（md5=$NEW_MD5），跳过"
        exit 0
    fi
    ui_print "- 入口 APK 需同步（已装 versionCode=${CUR_VC:-未知} md5=${CUR_MD5:-未知}，模块 ${MOD_VC:-未知} md5=${NEW_MD5:-未知}），覆盖安装"
else
    ui_print "- 入口 APK 未安装，首次安装"
fi

if pm install -r -d --user 0 "$APK"; then
    ui_print "- 入口 APK 安装成功（无需重启即可在 LSPosed 管理器看到）"
    ui_print "- 首次安装：请先在 LSPosed 管理器里打开本模块一次，再重启手机"
else
    ui_print "! 入口 APK 安装失败，重启后 service.sh 会再试一次"
fi
