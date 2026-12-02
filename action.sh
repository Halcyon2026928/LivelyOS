#!/system/bin/sh
# 灵动窗口模块 action.sh（KernelSU 模块操作按钮）
#   sh action.sh log       -> 实时 tail -f
#   sh action.sh export    -> 打包日志到 /sdcard/Download
#   sh action.sh status    -> 加载状态 / 覆盖目标 / 挂载结果
#   sh action.sh uninstall -> 安全卸载（下次开机移除）

MODDIR=${0%/*}
. "$MODDIR/common.sh"

case "$1" in
log)
    _f=$(fw_logfile)
    echo "logfile: $_f"
    tail -n 40 -f "$_f"
    ;;
export)
    _d=$(fw_logdir)
    _out=/sdcard/Download/flexwin_logs_$(date +%F_%H%M).tgz
    ( cd "$_d" && tar -czf "$_out" . 2>/dev/null )
    if [ -f "$_out" ]; then
        echo "exported: $_out ($(stat -c %s "$_out") bytes)"
    else
        echo "export FAILED, logdir=$_d"
    fi
    ;;
status)
    echo "== module =="
    if [ -f "$MODDIR/remove" ]; then
        echo "state: 待移除 (remove 标记存在)"
    elif [ -f "$MODDIR/disable" ]; then
        echo "state: 已禁用 (disable 标记存在)"
    else
        echo "state: 已启用"
    fi
    echo "debug=$(fw_debug)  logdir=$(fw_logdir)  logfile=$(fw_logfile)"
    echo "== device =="
    echo "device=$(getprop ro.product.device) release=$(getprop ro.build.version.release) oplusrom=$(getprop ro.build.version.oplusrom) selinux=$(getenforce 2>/dev/null)"
    echo "systemui_pid=$(pidof com.android.systemui)"
    echo "== targets =="
    for t in $(fw_targets); do
        src="$MODDIR/system$t"
        if [ -f "$src" ]; then
            mounted=no
            grep -F "$t" /proc/mounts >/dev/null 2>&1 && mounted=yes
            echo "$t  module_file=yes($(stat -c %s "$src"))  mounted=$mounted"
        else
            echo "$t  module_file=no"
        fi
    done
    echo "== mount entries =="
    grep -E 'oplus-services|SystemUI' /proc/mounts | head -n 10
    ;;
uninstall)
    touch "$MODDIR/disable"
    touch "$MODDIR/remove"
    sync
    echo "已标记移除；重启后 KernelSU 会清理本模块，重启前功能保持现状"
    ;;
*)
    echo "usage: sh action.sh log|export|status|uninstall"
    ;;
esac
