#!/system/bin/sh
# KernelSU 安装阶段钩子：刷模块时就把 LSPosed 入口 APK 装上，
# 不必等重启后由 service.sh 补装（LSPosed 管理器打开即可看到模块）。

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

ui_print "- 安装/覆盖 LSPosed 入口 APK"
if pm install -r -d --user 0 "$APK"; then
    ui_print "- 入口 APK 安装成功（无需重启即可在 LSPosed 管理器看到）"
else
    ui_print "! 入口 APK 安装失败，重启后 service.sh 会再试一次"
fi
