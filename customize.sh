#!/system/bin/sh
# KernelSU 安装阶段钩子：刷模块时就把 LSPosed 入口 APK 装上，
# 不必等重启后由 service.sh 补装（LSPosed 管理器打开即可看到模块）。
#
# 已装 APK 与模块内 APK 完全一致时必须跳过覆盖安装：
# 覆盖安装会换掉 /data/app 下 APK 的实际路径，而 LSPosed 重启时仍按数据库里的旧路径解析模块，
# 解析失败会让 system_server 侧的模块整体不注入（音量键接管 VolumeKeyHook、锁屏保活 KeepAliveHook 全部失效）。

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

NEW_MD5=$(md5sum "$APK" 2>/dev/null | cut -d' ' -f1)
CUR_PATH=$(pm path "$PKG" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
CUR_MD5=""
if [ -n "$CUR_PATH" ] && [ -f "$CUR_PATH" ]; then
    CUR_MD5=$(md5sum "$CUR_PATH" 2>/dev/null | cut -d' ' -f1)
fi

if [ -n "$NEW_MD5" ] && [ "$CUR_MD5" = "$NEW_MD5" ]; then
    ui_print "- 入口 APK 已是最新（md5=$NEW_MD5），跳过覆盖安装"
    exit 0
fi

ui_print "- 安装/覆盖 LSPosed 入口 APK"
if pm install -r -d --user 0 "$APK"; then
    ui_print "- 入口 APK 安装成功（无需重启即可在 LSPosed 管理器看到）"
    ui_print "- 本次是真实更新：请先在 LSPosed 管理器里打开本模块一次，再重启手机"
else
    ui_print "! 入口 APK 安装失败，重启后 service.sh 会再试一次"
fi
