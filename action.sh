#!/system/bin/sh
# 灵动窗口移植：状态 / 日志 / 自愈控制
MODDIR=${0%/*}
DATA=/data/adb/flexwin_port

case "$1" in
  log)
    logcat -d -v time -s FlexWin *:E
    ;;
  boot)
    cat "$DATA/boot.log"
    ;;
  status)
    echo "boot_count : $(cat "$DATA/boot_count" 2>/dev/null)"
    echo "skip_mount : $(cat "$DATA/skip_mount" 2>/dev/null || echo none)"
    for JAR in oplus-services.jar services.jar; do
      echo "[$JAR] payload=$(stat -c %s "$MODDIR/payload/framework/$JAR" 2>/dev/null) system=$(stat -c %s /system/framework/$JAR 2>/dev/null)"
    done
    tail -n 15 "$DATA/boot.log" 2>/dev/null
    ;;
  reset)
    echo 0 > "$DATA/boot_count"
    rm -f "$DATA/skip_mount"
    echo "counter reset, mount re-enabled on next boot"
    ;;
  skip)
    echo "skip requested by user at $(date '+%F %T')" > "$DATA/skip_mount"
    echo "mount disabled from next boot; run 'reset' to re-enable"
    ;;
  remount|reload)
    sh "$MODDIR/fw_soft_reload.sh" --apply "$MODDIR"
    echo "payload remounted; run soft reboot to reload system_server"
    ;;
  unload)
    sh "$MODDIR/fw_soft_reload.sh" --unload
    echo "unloaded: jars detached, caches cleared, module dirs removed; soft reboot to finish"
    ;;
  export)
    tar -czf /sdcard/flexwin_logs.tar.gz -C "$DATA" logs 2>/dev/null
    echo /sdcard/flexwin_logs.tar.gz
    ;;
  *)
    echo "usage: action.sh log|boot|status|reset|skip|remount|unload|export"
    ;;
esac
