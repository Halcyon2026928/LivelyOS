#!/system/bin/sh
# 模块卸载时清理临时文件；/sdcard 下的历史日志保留作为证据
MODDIR=${0%/*}
. "$MODDIR/common.sh"

pkill -f "logcat -v threadtime -b main,system,crash" 2>/dev/null
pkill -f "logcat -v threadtime -b events" 2>/dev/null
rm -f /data/local/tmp/flexwin_avc_last 2>/dev/null
rm -rf "$FALLBACK_LOG" 2>/dev/null
log -t "$TAG" "uninstall: cleaned temp files (sdcard logs kept)"
