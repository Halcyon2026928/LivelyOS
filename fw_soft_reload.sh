#!/system/bin/sh
# 灵动窗口移植：软重启热重载（重新 bind 两个系统 jar + 更新资源包 + 清 ART 缓存）
# 另外承担软重启卸载：KSU 的 remove 标记只在开机早期处理，软重启不走那一套，
# 所以由常驻的 --watch 检测到卸载标记后自己解绑、清缓存、删目录。
# 用法：
#   fw_soft_reload.sh --apply [payload_root]
#   fw_soft_reload.sh --watch
#   fw_soft_reload.sh --unload

MODDIR=${MODDIR_OVERRIDE:-${0%/*}}
DATA=/data/adb/flexwin_port
LOG=$DATA/boot.log
UPD=/data/adb/modules_update/flexwin_port

log() {
  echo "$(date '+%F %T') [soft] $*" >> "$LOG"
}

# 确保在 init 的全局 mount namespace 里操作；shared->slave 传播会同步进 system_server
enter_init_mnt_ns() {
  [ -r /proc/1/ns/mnt ] || return 0
  my=$(readlink /proc/self/ns/mnt 2>/dev/null)
  in=$(readlink /proc/1/ns/mnt 2>/dev/null)
  if [ -n "$my" ] && [ -n "$in" ] && [ "$my" != "$in" ]; then
    exec nsenter -t 1 -m sh "$0" "$@"
  fi
}

apply_payload() {
  ROOT="$1"
  [ -n "$ROOT" ] || ROOT="$MODDIR"
  log "apply start root=$ROOT"

  for JAR in oplus-services.jar services.jar; do
    TARGET=/system/framework/$JAR
    PAYLOAD=$ROOT/payload/framework/$JAR
    if [ ! -f "$TARGET" ]; then
      log "[$JAR] target missing"
      continue
    fi
    if [ ! -f "$PAYLOAD" ]; then
      log "[$JAR] payload missing -> skip"
      continue
    fi
    chcon u:object_r:system_file:s0 "$PAYLOAD" 2>>"$LOG"
    if grep -F " $TARGET " /proc/self/mountinfo >/dev/null 2>&1; then
      if ! umount "$TARGET" >>"$LOG" 2>&1; then
        log "[$JAR] umount busy -> lazy umount"
        umount -l "$TARGET" >>"$LOG" 2>&1
      fi
    fi
    if mount -o bind "$PAYLOAD" "$TARGET" >>"$LOG" 2>&1; then
      log "[$JAR] bind ok -> $(stat -c %s "$TARGET" 2>/dev/null)"
    else
      log "[$JAR] bind FAILED"
    fi
  done

  RES_SRC=$ROOT/payload/res/lively_res.apk
  RES_DST=/data/system/lively_res.apk
  if [ -f "$RES_SRC" ]; then
    NEW=$RES_DST.fwnew
    if cp -f "$RES_SRC" "$NEW" 2>>"$LOG" && \
       chown 1000:1000 "$NEW" 2>>"$LOG" && \
       chmod 644 "$NEW" 2>>"$LOG" && \
       chcon u:object_r:system_file:s0 "$NEW" 2>>"$LOG" && \
       mv -f "$NEW" "$RES_DST" 2>>"$LOG"; then
      log "[res] updated -> $(stat -c %s "$RES_DST" 2>/dev/null)"
    else
      log "[res] update FAILED"
      rm -f "$NEW" 2>/dev/null
    fi
  fi

  # 清掉这两个系统 jar 可能生成的 ART/dalvik 缓存（系统分区预优化文件保持不动）
  for D in /data/dalvik-cache/arm64 /data/dalvik-cache/arm; do
    [ -d "$D" ] || continue
    rm -f "$D"/system@framework@oplus-services.jar* "$D"/system@framework@services.jar* 2>/dev/null
  done
  log "apply done root=$ROOT"
}

# 软重启卸载：解绑本模块的框架 jar、删资源包与缓存、删模块目录和残留。
# 必须在 init 的 mount namespace 里执行，否则解不掉 system_server 那边的绑定。
do_unload() {
  log "unload start"

  for JAR in oplus-services.jar services.jar; do
    TARGET=/system/framework/$JAR
    i=0
    while [ $i -lt 20 ]; do
      if grep -F " $TARGET " /proc/self/mountinfo 2>/dev/null | grep -F 'flexwin' >/dev/null 2>&1; then
        if ! umount "$TARGET" >>"$LOG" 2>&1; then
          umount -l "$TARGET" >>"$LOG" 2>&1
        fi
        i=$((i + 1))
      else
        break
      fi
    done
    log "[$JAR] unload left=$(grep -F " $TARGET " /proc/self/mountinfo 2>/dev/null | grep -c -F 'flexwin')"
  done

  rm -f /data/system/lively_res.apk 2>/dev/null
  log "[res] removed"

  for D in /data/dalvik-cache/arm64 /data/dalvik-cache/arm; do
    [ -d "$D" ] || continue
    rm -f "$D"/system@framework@oplus-services.jar* "$D"/system@framework@services.jar* 2>/dev/null
  done
  log "[cache] cleared"

  wpid=$(cat "$DATA/soft_reload.pid" 2>/dev/null)
  if [ -n "$wpid" ] && [ "$wpid" != "$$" ]; then
    kill "$wpid" 2>/dev/null
    log "[watch] killed $wpid"
  fi
  rm -f "$DATA/soft_reload.pid" "$DATA/soft_reload.sig" 2>/dev/null

  for P in /data/adb/modules/flexwin_port* /data/adb/modules_update/flexwin_port* \
           /data/adb/flexwin_port.* /data/adb/flexwin_port_old*; do
    [ -e "$P" ] || continue
    rm -rf "$P" 2>>"$LOG"
    log "[rm] $P rc=$?"
  done

  tar -czf /sdcard/flexwin_uninstall.log.tar.gz -C "$DATA" boot.log probe.log logs 2>/dev/null
  log "unload done, dirs removed"
  rm -rf "$DATA" 2>/dev/null
}

sig_of() {
  ROOT="$1"
  for F in "$ROOT/payload/framework/oplus-services.jar" "$ROOT/payload/framework/services.jar" "$ROOT/payload/res/lively_res.apk"; do
    if [ -f "$F" ]; then
      stat -c '%n|%s|%Y|%i' "$F" 2>/dev/null
    else
      echo "missing|$F"
    fi
  done | tr '\n' ';'
}

pick_root() {
  if [ -f "$UPD/.fw_ready" ] && \
     [ -f "$UPD/payload/framework/oplus-services.jar" ] && \
     [ -f "$UPD/payload/framework/services.jar" ]; then
    echo "$UPD"
  else
    echo "$MODDIR"
  fi
}

case "$1" in
  --apply)
    enter_init_mnt_ns --apply "$2"
    mkdir -p "$DATA"
    apply_payload "$2"
    ;;
  --watch)
    enter_init_mnt_ns --watch
    mkdir -p "$DATA"
    PIDFILE=$DATA/soft_reload.pid
    if [ -f "$PIDFILE" ]; then
      oldpid=$(cat "$PIDFILE" 2>/dev/null)
      if [ -n "$oldpid" ] && tr '\0' ' ' < "/proc/$oldpid/cmdline" 2>/dev/null | grep -q 'fw_soft_reload.sh'; then
        kill "$oldpid" 2>/dev/null
      fi
    fi
    echo $$ > "$PIDFILE"
    LAST_PID=""
    ROOT=$(pick_root)
    LAST_SIG=$(sig_of "$ROOT")
    echo "$LAST_SIG" > "$DATA/soft_reload.sig"
    log "watch start root=$ROOT"
    while :; do
      # KSU 卸载只写 remove 标记、软重启不跑开机清理，这里自己补完整卸载
      if [ -f "/data/adb/modules/flexwin_port/remove" ] || [ ! -d "$MODDIR" ]; then
        log "module removed -> unload"
        sh "$0" --unload
        exit 0
      fi
      if [ -f "$DATA/skip_mount" ]; then
        sleep 1
        continue
      fi
      ROOT=$(pick_root)
      SIG=$(sig_of "$ROOT")
      CURPID=$(pidof system_server 2>/dev/null | tr '\n' ' ')
      if [ "$SIG" != "$LAST_SIG" ]; then
        log "payload changed root=$ROOT -> apply"
        apply_payload "$ROOT"
        LAST_SIG=$(sig_of "$ROOT")
        echo "$LAST_SIG" > "$DATA/soft_reload.sig"
      elif [ -n "$CURPID" ] && [ -n "$LAST_PID" ] && [ "$CURPID" != "$LAST_PID" ]; then
        log "system_server pid changed $LAST_PID -> $CURPID"
      fi
      LAST_PID="$CURPID"
      sleep 0.5
    done
    ;;
  --unload)
    enter_init_mnt_ns --unload
    # 已进 init 的 mount namespace；拷一份到 /data/local/tmp 再执行，
    # 免得删模块目录时正在读的脚本自己也一起没了
    RUN=/data/local/tmp/fw_unload_$$.sh
    if cp -f "$0" "$RUN" 2>/dev/null; then
      chmod 755 "$RUN" 2>/dev/null
      MODDIR_OVERRIDE="$MODDIR" sh "$RUN" --unload-body
      rm -f "$RUN" 2>/dev/null
    else
      do_unload
    fi
    ;;
  --unload-body)
    do_unload
    ;;
  *)
    echo "usage: $0 --apply [payload_root] | --watch | --unload"
    ;;
esac