#!/system/bin/sh
# 灵动窗口移植 KSU 模块 - 开机后服务阶段（含自愈复位）
MODDIR=${0%/*}
DATA=/data/adb/flexwin_port
LOG=$DATA/boot.log
LOGDIR=$DATA/logs

log() {
  echo "$(date '+%F %T') $*" >> "$LOG"
}

mkdir -p "$LOGDIR" "$DATA"
log "service.sh start"

# 随模块附带 LSPosed 入口 APK：只负责「首次装上」，装完即与模块解耦。
# 已装时一律跳过，不再做 md5 比对、不再覆盖——LSP 之后走自己的 APK 更新，
# KSU 也只有刷入新模块才动它（那一步由 customize.sh 负责同步），两边独立升级互不影响。
fw_ensure_lsp_apk() {
  apk_lsp="$MODDIR/payload/livelyport_rmx3820.apk"
  pkg_lsp=io.github.halcyon2026928.gt8plivelyos
  old_pkg_lsp=com.livelyport.rmx3820
  [ -f "$apk_lsp" ] || { log "lsp: 模块内未附带入口 APK"; return 1; }

  installed_lsp=$(pm path "$pkg_lsp" 2>/dev/null | sed -n 's/^package://p' | head -n 1)
  if [ -n "$installed_lsp" ]; then
    log "lsp: 入口 APK 已安装（$installed_lsp），跳过不覆盖"
    return 0
  fi

  log "lsp: 入口 APK 未安装，开始安装"
  pm list packages 2>/dev/null | grep -q "^package:$old_pkg_lsp$" && pm uninstall "$old_pkg_lsp" >/dev/null 2>&1
  i_lsp=0
  while [ $i_lsp -lt 60 ]; do
    pm path android >/dev/null 2>&1 && break
    sleep 1
    i_lsp=$((i_lsp + 1))
  done
  if pm install -r -d --user 0 "$apk_lsp" >/dev/null 2>&1; then
    log "lsp: 入口 APK 已安装（${i_lsp}s 后 pm 就绪）"
  else
    log "lsp: 入口 APK 安装失败，可在 LSPosed 管理器手动安装"
    return 1
  fi
}
fw_ensure_lsp_apk

for JAR in oplus-services.jar services.jar; do
  F=/system/framework/$JAR
  [ -f "$F" ] && log "[$JAR] loaded size=$(stat -c %s "$F") sha256=$(sha256sum "$F" | cut -d' ' -f1)"
done

# ===== 软重启热重载守护：payload 更新后自动重挂 jar 并更新资源包 =====
# 守护从 /data/local/tmp 的副本启动，这样模块目录被删（软重启卸载）后仍能跑完清理
if [ -f "$MODDIR/fw_soft_reload.sh" ]; then
  WSC=/data/local/tmp/fw_soft_reload.sh
  if cp -f "$MODDIR/fw_soft_reload.sh" "$WSC" 2>/dev/null; then
    chmod 755 "$WSC" 2>/dev/null
    MODDIR_OVERRIDE="$MODDIR" nohup sh "$WSC" --watch >/dev/null 2>&1 &
    log "soft reload watcher started (tmp copy)"
  else
    nohup sh "$MODDIR/fw_soft_reload.sh" --watch >/dev/null 2>&1 &
    log "soft reload watcher started"
  fi
fi

# 等系统真正起来（boot_completed）再复位计数；起不来则计数保留，下次开机跳过挂载
(
  i=0
  while [ $i -lt 180 ]; do
    if [ "$(getprop sys.boot_completed)" = "1" ]; then
      echo 0 > "$DATA/boot_count"
      log "SELF-HEAL: boot_completed, counter reset to 0"
      exit 0
    fi
    sleep 2
    i=$((i + 1))
  done
  log "SELF-HEAL: boot_completed timeout, counter kept"
) &
