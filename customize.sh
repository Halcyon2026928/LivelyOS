#!/system/bin/sh
# KernelSU 安装阶段钩子：刷模块时把 LSPosed 入口 APK 装上，
# 不必等重启后由 service.sh 补装（LSPosed 管理器打开即可看到模块）。
#
# 判断规则：
#   未安装                       -> 装
#   已装内容与模块 APK 完全一致     -> 跳过
#   其余（同版但内容更新、或加装较旧）-> 覆盖安装
# 本项目版本号长期固定，只靠 versionCode 分不出新旧，因此一律用 md5 做判据：
# 内容不一致就覆盖安装，刷模块即把模块里的 LSP 同步到手机上（LSP 侧自己升级过的版本会被同步回模块内这份）。

MODPATH=${MODPATH:-${0%/*}}

ui_print() { echo "$1"; }

APK="$MODPATH/payload/livelyport_rmx3820.apk"
PKG=io.github.halcyon2026928.gt8plivelyos
OLD_PKG=com.livelyport.rmx3820

if [ ! -f "$APK" ]; then
    ui_print "- 未找到入口 APK，跳过"
    exit 0
fi

# 模块包解压完成后立即将新 payload 挂到系统框架，随后由 service.sh 守护进程监听后续更新；
# 用户软重启（重启 system_server/framework）即可加载新 jar，无需硬重启。
touch "$MODPATH/.fw_ready" 2>/dev/null
if [ -f "$MODPATH/fw_soft_reload.sh" ]; then
    sh "$MODPATH/fw_soft_reload.sh" --apply "$MODPATH"
    ui_print "- 已重挂系统框架 payload（软重启后生效）"
fi

if pm list packages 2>/dev/null | grep -q "^package:$OLD_PKG$"; then
    ui_print "- 卸载旧包名入口 APK"
    pm uninstall "$OLD_PKG" >/dev/null 2>&1
fi

NEW_MD5=$(md5sum "$APK" 2>/dev/null | cut -d' ' -f1)
CUR_PATH=$(pm path "$PKG" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
CUR_MD5=""
if [ -n "$CUR_PATH" ]; then
    [ -f "$CUR_PATH" ] && CUR_MD5=$(md5sum "$CUR_PATH" 2>/dev/null | cut -d' ' -f1)
    if [ -n "$NEW_MD5" ] && [ "$CUR_MD5" = "$NEW_MD5" ]; then
        ui_print "- 入口 APK 与模块内容一致（md5=$NEW_MD5），跳过"
        exit 0
    fi
    ui_print "- 入口 APK 需同步（已装 md5=${CUR_MD5:-未知}，模块 md5=${NEW_MD5:-未知}），覆盖安装"
else
    ui_print "- 入口 APK 未安装，首次安装"
fi

if pm install -r -d --user 0 "$APK"; then
    ui_print "- 入口 APK 安装成功（无需重启即可在 LSPosed 管理器看到）"
    ui_print "- 首次安装：请先在 LSPosed 管理器里打开本模块一次，再重启手机"
else
    ui_print "! 入口 APK 安装失败，重启后 service.sh 会再试一次"
fi