#!/system/bin/sh
# 灵动窗口 KSU 模块主服务：等待开机完成 -> 记录环境 -> 校验挂载 -> 常驻日志监听

MODDIR=${0%/*}
. "$MODDIR/common.sh"

fw_logfile_now=$(fw_logfile)

# 等待开机完成（最多 180s）
_i=0
while [ "$(fw_uptime_boot)" != "1" ] && [ $_i -lt 180 ]; do
    sleep 1
    _i=$((_i + 1))
done

fw_log I "service: boot_completed after ${_i}s"

# 0. 开机成功 -> 清零自愈计数，下次启动恢复正常挂载
if [ "$(fw_uptime_boot)" = "1" ]; then
    rm -f /data/adb/flexwin/boot_try /data/adb/flexwin/oplus_try 2>/dev/null
    fw_log I "boot_guard: 本次开机成功，已清零尝试计数"
fi

# 0.5 随模块附带 LSPosed 入口 APK：已装版本与模块内 APK 内容一致时不重复安装
#     只有「未安装」或「模块内 APK 变了（新版本刷入）」才装一次，避免每次开机都重装。
fw_ensure_lsp_apk() {
    _apk="$MODDIR/payload/livelyport_rmx3820.apk"
    _pkg=io.github.halcyon2026928.livelyos
    _old_pkg=com.livelyport.rmx3820
    _stamp=/data/adb/flexwin/lsp_apk.md5
    [ -f "$_apk" ] || { fw_log W "lsp: 模块内未附带入口 APK"; return 1; }

    _want=$(md5sum "$_apk" 2>/dev/null | cut -d' ' -f1)
    _installed=$(pm path "$_pkg" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
    _have=""
    [ -n "$_installed" ] && [ -f "$_installed" ] && _have=$(md5sum "$_installed" 2>/dev/null | cut -d' ' -f1)
    _stamped=""
    [ -f "$_stamp" ] && _stamped=$(tr -d ' \r\n' < "$_stamp" 2>/dev/null)

    if [ -n "$_want" ] && [ -n "$_installed" ]; then
        if [ "$_have" = "$_want" ] || [ "$_stamped" = "$_want" ]; then
            fw_log I "lsp: 入口 APK 与模块一致（$_want），跳过安装"
            return 0
        fi
        fw_log I "lsp: 入口 APK 不一致（已装=${_have:-未知} 模块=$_want），安装一次"
    else
        fw_log I "lsp: 入口 APK 未安装，开始安装"
    fi

    pm list packages 2>/dev/null | grep -q "^package:$_old_pkg$" && pm uninstall "$_old_pkg" >/dev/null 2>&1
    _i2=0
    while [ $_i2 -lt 60 ]; do
        pm path android >/dev/null 2>&1 && break
        sleep 1
        _i2=$((_i2 + 1))
    done
    if pm install -r -d --user 0 "$_apk" >/dev/null 2>&1; then
        [ -n "$_want" ] && echo "$_want" > "$_stamp" 2>/dev/null
        fw_log I "lsp: 入口 APK 已安装（${_i2}s 后 pm 就绪，md5=$_want）"
    else
        fw_log E "lsp: 入口 APK 安装失败，可在 LSPosed 管理器手动安装"
        return 1
    fi
}

fw_ensure_lsp_apk

# 1. 环境检测
fw_log I "env: kernel=$(uname -r) uid=$(id -u) su=$(command -v su >/dev/null 2>&1 && echo ok || echo none)"
fw_log I "env: modules_dir=$(ls -d /data/adb/modules 2>/dev/null) ksu_dir=$(ls -d /data/adb/ksu 2>/dev/null)"
fw_log I "env: selinux=$(getenforce 2>/dev/null) sdk=$(getprop ro.build.version.sdk)"

# 2. 机型校验
if ! fw_check_device; then
    fw_log E "service: device mismatch, disable module"
    touch "$MODDIR/disable"
    exit 1
fi

# 3. BOOTCLASSPATH
fw_dump_bootclasspath

# 3.5 SystemUI 补丁已废弃：重签名 apk 会丢失平台签名，READ_FRAME_BUFFER 被拒导致
#     wmshell.main 崩溃循环。UI 入口改由 LSPosed 模块注入，这里不再碰 SystemUI。


# 4/5. overlay + bind mount 结果
fw_log I "service: overlay check begin (module system dir=$(ls -d "$MODDIR/system" 2>/dev/null))"
fw_check_mount
fw_log I "service: overlay check end"
_mnt=$(grep -F "$MODDIR/system" /proc/mounts 2>/dev/null | head -n 3)
[ -n "$_mnt" ] && fw_log I "service: mount entry: $_mnt"

# 13. SELinux deny 开机快照
fw_dump_avc

# SystemUI 是否活着（供崩溃排查定位）
_sui=$(pidof com.android.systemui)
fw_log I "service: systemui_pid=${_sui:-none}"

# 日志监听：main/system/crash 只收本模块与崩溃，events 收进程生死
start_logcat() {
    _logf=$(fw_logfile)
    if [ "$(fw_debug)" = "1" ]; then
        _filter="FlexWin:* FlexPanel:* FlexDock:* AndroidRuntime:E am_crash:*"
    else
        _filter="FlexWin:W FlexWin:E FlexPanel:W FlexPanel:E AndroidRuntime:E am_crash:*"
    fi
    ( logcat -v threadtime -b main,system,crash -s $_filter 2>/dev/null \
      | while IFS= read -r _l; do printf '%s [logcat] %s\n' "$(date '+%F %T.%N' | cut -c1-23)" "$_l" >> "$_logf"; done ) &
    ( logcat -v threadtime -b events -s am_kill am_proc_died am_crash am_anr 2>/dev/null \
      | while IFS= read -r _l; do printf '%s [event] %s\n' "$(date '+%F %T.%N' | cut -c1-23)" "$_l" >> "$_logf"; done ) &
    fw_log I "service: logcat listeners started -> $_logf"
}

start_logcat

# 定期补抓 avc deny（每 5 分钟增量）
(
    while true; do
        sleep 300
        dmesg 2>/dev/null | grep -F 'avc: denied' | tail -n 20 > /data/local/tmp/flexwin_avc_last 2>/dev/null
        while IFS= read -r _line; do
            printf '%s %s/W: avc: %s\n' "$(date '+%F %T.%N' | cut -c1-23)" "$TAG" "$_line" >> "$(fw_logfile)"
        done < /data/local/tmp/flexwin_avc_last
    done
) &

fw_log I "service: done, logfile=$fw_logfile_now"
