#!/system/bin/sh
# 灵动窗口模块公共函数，被 post-fs-data.sh / service.sh / action.sh source

MODID=flexwin
MODDIR=/data/adb/modules/$MODID
APPID=com.rmx3820.gt8flexwin
LOGDIR=/sdcard/Android/data/$APPID/logs
FALLBACK_LOG=/data/local/tmp/flexwin
TAG=FlexWin
MAX_LOGSIZE=8388608

# debug 开关：1 => VERBOSE，0 => 只打 W/E
fw_debug() {
    _d=$(grep -m1 '^debug=' "$MODDIR/module.prop" 2>/dev/null | cut -d= -f2 | tr -d ' \r')
    [ -z "$_d" ] && _d=0
    echo "$_d"
}

fw_logdir() {
    if mkdir -p "$LOGDIR" 2>/dev/null && [ -w "$LOGDIR" ]; then
        echo "$LOGDIR"
    else
        mkdir -p "$FALLBACK_LOG" 2>/dev/null
        echo "$FALLBACK_LOG"
    fi
}

fw_logfile() {
    echo "$(fw_logdir)/flexwin_$(date +%F).log"
}

# fw_log <级别字母> <消息...>
fw_log() {
    _lvl=$1
    shift
    _f=$(fw_logfile)
    case "$_lvl" in
        V|v) [ "$(fw_debug)" = "1" ] || return 0 ;;
        D|d) [ "$(fw_debug)" = "1" ] || return 0 ;;
    esac
    if [ -f "$_f" ]; then
        _sz=$(stat -c %s "$_f" 2>/dev/null)
        if [ -n "$_sz" ] && [ "$_sz" -gt "$MAX_LOGSIZE" ]; then
            mv -f "$_f" "$_f.1" 2>/dev/null
        fi
    fi
    printf '%s %s/%s: %s\n' "$(date '+%F %T.%N' 2>/dev/null | cut -c1-23)" "$TAG" "$_lvl" "$*" >> "$_f" 2>/dev/null
    log -t "$TAG" -p "$(echo "$_lvl" | tr 'VDIWEF' 'vdiwef' 2>/dev/null)" "$*" 2>/dev/null
}

# 机型校验：RMX3820（codename RE5C33）+ Android 16
fw_check_device() {
    _dev=$(getprop ro.product.device)
    _model=$(getprop ro.product.model)
    _rel=$(getprop ro.build.version.release)
    _rom=$(getprop ro.build.version.oplusrom)
    fw_log I "device check: device=$_dev model=$_model release=$_rel oplusrom=$_rom sdk=$(getprop ro.build.version.sdk)"
    [ "$_rel" = "16" ] || return 1
    [ "$_model" = "RMX3820" ] || [ "$_dev" = "RMX3820" ] || [ "$_dev" = "RE5C33" ]
}

# 目标覆盖清单
fw_targets() {
    grep -v '^#' "$MODDIR/flexwin.conf" 2>/dev/null | tr -d ' \r' | grep -v '^$'
}

# 逐个目标检查 overlay 是否生效
fw_check_mount() {
    for t in $(fw_targets); do
        src="$MODDIR/system$t"
        if [ ! -f "$src" ]; then
            fw_log I "mount skip (module file absent): $t"
            continue
        fi
        if grep -F "$t" /proc/mounts >/dev/null 2>&1; then
            fw_log I "mount ok: $t"
        else
            fw_log E "mount FAIL: $t"
        fi
    done
}

# BOOTCLASSPATH / CLASSPATH dump（从 zygote 与 app_process 的 environ 取）
fw_dump_bootclasspath() {
    _dump=""
    for _p in $(pidof zygote64) $(pidof zygote); do
        _e=$(tr '\0' '\n' < "/proc/$_p/environ" 2>/dev/null | grep -E '^(BOOTCLASSPATH|SYSTEMSERVERCLASSPATH|CLASSPATH)=' )
        [ -n "$_e" ] && _dump="$_dump
pid=$_p $_e"
    done
    if [ -z "$_dump" ]; then
        fw_log W "bootclasspath dump: zygote pid not found, fallback getprop"
        _dump="getprop BOOTCLASSPATH=$(getprop BOOTCLASSPATH)
SYSTEMSERVERCLASSPATH=$(getprop SYSTEMSERVERCLASSPATH)"
    fi
    fw_log I "BOOTCLASSPATH dump begin$_dump"
    fw_log I "BOOTCLASSPATH dump end"
}

# SELinux deny 快照
fw_dump_avc() {
    _avc=$(dmesg 2>/dev/null | grep -F 'avc: denied' | tail -n 60)
    if [ -n "$_avc" ]; then
        fw_log W "avc denied (dmesg snapshot):"
        echo "$_avc" | while read -r _line; do
            fw_log W "avc: $_line"
        done
    else
        fw_log I "avc denied: none in dmesg"
    fi
}

fw_uptime_boot() {
    getprop sys.boot_completed 2>/dev/null | tr -d '\r'
}
