#!/system/bin/sh
# 灵动窗口移植 KSU 模块 - 开机早期阶段（双 jar + 开机自愈）
# 自愈策略：payload 不放 system/，全部由本脚本 bind；连续 2 次进 post-fs-data 仍未 boot_completed 则永久跳过挂载。
MODDIR=${0%/*}
DATA=/data/adb/flexwin_port
LOG=$DATA/boot.log
BACKUP=$DATA/backup
FLAG=$DATA/skip_mount
CNTF=$DATA/boot_count

log() {
  echo "$(date '+%F %T') $*" >> "$LOG"
}

mkdir -p "$DATA" "$BACKUP"
log "===== post-fs-data start, module=$MODDIR ====="


# 用户手动标记跳过（action.sh skip）
if [ -f "$FLAG" ]; then
  log "skip_mount flag present -> no mount this boot"
  exit 0
fi

CNT=$(cat "$CNTF" 2>/dev/null)
[ -z "$CNT" ] && CNT=0
CNT=$((CNT + 1))
echo "$CNT" > "$CNTF"
log "boot attempt #$CNT"

if [ "$CNT" -ge 2 ]; then
  log "SELF-HEAL: previous boot did not reach boot_completed -> skip mount permanently"
  echo "skipped after bootloop guard at $(date '+%F %T')" > "$FLAG"
  exit 0
fi

log "BOOTCLASSPATH=$BOOTCLASSPATH"
log "SYSTEMSERVERCLASSPATH=$SYSTEMSERVERCLASSPATH"

for JAR in oplus-services.jar services.jar; do
  TARGET=/system/framework/$JAR
  PAYLOAD=$MODDIR/payload/framework/$JAR
  [ -f "$TARGET" ] || { log "[$JAR] target missing"; continue; }

  log "[$JAR] system size=$(stat -c %s "$TARGET") sha256=$(sha256sum "$TARGET" | cut -d' ' -f1)"
  if [ ! -f "$BACKUP/$JAR.orig" ]; then
    cp -f "$TARGET" "$BACKUP/$JAR.orig" && log "[$JAR] backup written"
  fi

  if [ -f "$PAYLOAD" ]; then
    log "[$JAR] payload size=$(stat -c %s "$PAYLOAD") sha256=$(sha256sum "$PAYLOAD" | cut -d' ' -f1)"
    chcon u:object_r:system_file:s0 "$PAYLOAD" 2>>"$LOG" && log "[$JAR] chcon system_file ok" || log "[$JAR] chcon failed"
    if mount -o bind "$PAYLOAD" "$TARGET" >> "$LOG" 2>&1; then
      log "[$JAR] bind mount ok -> $(stat -c %s "$TARGET")"
    else
      log "[$JAR] bind mount FAILED"
    fi
  else
    log "[$JAR] payload missing, skip"
  fi
done

# ===== 独立资源包：投放到 system_server 可读路径（/data/adb 对 system_server 不可读）
RES_SRC=$MODDIR/payload/res/lively_res.apk
RES_DST=/data/system/lively_res.apk
if [ -f "$RES_SRC" ]; then
  cp -f "$RES_SRC" "$RES_DST" && log "[res] copied -> $(stat -c %s "$RES_DST")"
  chown 1000:1000 "$RES_DST" 2>>"$LOG"
  chmod 644 "$RES_DST" 2>>"$LOG"
  chcon u:object_r:system_file:s0 "$RES_DST" 2>>"$LOG" && log "[res] chcon system_file ok" || log "[res] chcon failed"
else
  log "[res] payload res missing"
fi

# ===== 探针 1：全量日志直写盘（-f 由 logcat 自己写文件，不用管道，开机早期不会断流）
LOGDIR=$DATA/logs
mkdir -p "$LOGDIR"
nohup logcat -f "$LOGDIR/live.log" -b all -v threadtime -r 4096 -n 6 >/dev/null 2>&1 &

# ===== 探针 2：javalevel 文件标记 + 卡开机时 SIGQUIT 抓线程栈
MARK=/data/system/flexwin_probe.txt
PROBE=$DATA/probe.log
touch "$MARK" 2>/dev/null
chown 1000:1000 "$MARK" 2>/dev/null
chmod 666 "$MARK" 2>/dev/null
echo "===== probe armed $(date '+%F %T') =====" >> "$PROBE"

nohup sh -c "
DATA=/data/adb/flexwin_port
PROBE=\$DATA/probe.log
MARK=/data/system/flexwin_probe.txt
d1=0
d2=0
while :; do
  up=\$(cut -d. -f1 /proc/uptime)
  bc=\$(getprop sys.boot_completed)
  pid=\$(pidof system_server)
  mk=\$(tail -n 1 \$MARK 2>/dev/null)
  echo \"\$(date +%H:%M:%S) up=\${up}s boot=\${bc:-0} pid=\${pid:-0} mark=\${mk:-none}\" >> \$PROBE
  if [ \"\$bc\" = \"1\" ]; then
    echo \"probe: boot_completed at \${up}s\" >> \$PROBE
    exit 0
  fi
  if [ -n \"\$pid\" ]; then
    if [ \$up -ge 45 ] && [ \$d1 -eq 0 ]; then
      d1=1
      echo \"probe: SIGQUIT system_server(\$pid) at \${up}s\" >> \$PROBE
      ps -A -o PID,STAT,NAME 2>/dev/null | grep -E 'system_server|zygote' >> \$PROBE 2>&1
      echo '--- /proc/'\$pid'/stack ---' >> \$PROBE
      cat /proc/\$pid/stack >> \$PROBE 2>&1
      echo '--- wchan of threads ---' >> \$PROBE
      for t in /proc/\$pid/task/*; do
        echo \"\$(basename \$t) \$(cat \$t/comm 2>/dev/null) \$(cat \$t/wchan 2>/dev/null)\" >> \$PROBE
      done
      kill -3 \$pid 2>>\$PROBE
    fi
    if [ \$up -ge 100 ] && [ \$d2 -eq 0 ]; then
      d2=1
      echo \"probe: 2nd SIGQUIT at \${up}s, mark=\$(tail -n 1 \$MARK)\" >> \$PROBE
      mkdir -p \$DATA/logs/anr
      cp -f /data/anr/* \$DATA/logs/anr/ 2>/dev/null
      kill -3 \$pid 2>>\$PROBE
    fi
  fi
  sleep 3
done
" >> "$LOG" 2>&1 &
