#!/system/bin/sh
# 开机早期：机型校验 + BOOTCLASSPATH 早录（/sdcard 可能未就绪，日志走 fallback）

MODDIR=${0%/*}
. "$MODDIR/common.sh"

# 独立探针：早期日志不可靠时，也能确认脚本到底有没有被执行
echo "$(date '+%F %T') pfd-start pid=$$" >> /data/local/tmp/flexwin_boot.log 2>/dev/null

fw_log I "post-fs-data: start (kernel=$(uname -r))"

# Zygisk Next 兼容：enforce_denylist=2（仅还原挂载）会在 zygote 启动时
# 把本模块的 jar bind 从命名空间卸掉，system_server 实际仍读系统实体旧 jar。
# 本脚本在 zygiskd 启动前执行，这里恢复为“关闭”(0)，让 bind 对 system_server 可见。
_zn=/data/adb/zygisksu/denylist_enforce
if [ -f "$_zn" ] && [ "$(cat "$_zn" 2>/dev/null)" = "2" ]; then
    echo 0 > "$_zn"
    fw_log W "zygisk: denylist_enforce 2 -> 0（避免 system_server 的 jar bind 被卸载）"
fi

if ! fw_check_device; then
    fw_log E "device mismatch: 本模块仅适配 RMX3820 / Android 16，已自我禁用"
    touch "$MODDIR/disable"
    exit 1
fi

fw_dump_bootclasspath

# 早期替换 services.jar（必须在 zygote/system_server 启动前完成）
fw_apply_services_patch() {
    _p="$MODDIR/payload/services.jar"
    _t=/system/framework/services.jar
    [ -f "$_p" ] || { fw_log W "services: payload 缺失，跳过"; return 1; }
    chmod 644 "$_p" 2>/dev/null || fw_log W "services: chmod 失败"
    chcon u:object_r:system_file:s0 "$_p" 2>/dev/null || fw_log W "services: chcon 失败"
    if ! mount -o bind "$_p" "$_t"; then
        fw_log E "services: bind 挂载失败"
        return 1
    fi
    fw_log I "services: bind ok $(md5sum "$_t" 2>/dev/null | cut -d' ' -f1) <- payload"
    return 0
}

# 开机自愈：一次没起来就自动跳过挂载（下次开机不再尝试），保证能开机
# 计数按 boot_id 去重：同一次开机里 pfd.d 兜底入口 + KSU 直调会跑两遍，不能累加两次
fw_boot_guard() {
    [ -f "$MODDIR/force" ] && { fw_log I "boot_guard: force 模式，忽略自愈计数"; return 0; }
    _st=/data/adb/flexwin
    mkdir -p "$_st" 2>/dev/null
    _bid=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
    [ -z "$_bid" ] && _bid=unknown
    if [ "$(cat "$_st/boot_seen" 2>/dev/null)" = "$_bid" ]; then
        fw_log I "boot_guard: 同一次开机重复调用，跳过（本次已处理）"
        return 1
    fi
    echo "$_bid" > "$_st/boot_seen"
    _cnt=$(( $(cat "$_st/boot_try" 2>/dev/null || echo 0) + 1 ))
    echo "$_cnt" > "$_st/boot_try"
    fw_log I "boot_guard: 第 $_cnt 次尝试 (boot_id=$_bid)"
    if [ "$_cnt" -gt 1 ]; then
        fw_log E "boot_guard: 上次尝试未正常开机，本轮跳过 services.jar 挂载（清除 $_st/boot_try 后下次恢复）"
        return 1
    fi
    return 0
}

# 单变量测试开关：mode=both(默认) / oplus(只挂 oplus-services) / services(只挂 services) / none
_mode=$(cat "$MODDIR/mode" 2>/dev/null | tr -d '\r\n ')
[ -z "$_mode" ] && _mode=both

# oplus-services 补丁依赖 services.jar 里的 LogUtil.sDebug* 辅助方法，
# 只挂 oplus 时 system_server 会 NoSuchMethodError（开应用即软重启），
# 因此 oplus 只在 services 本次成功挂载后才允许挂载。
_svc_ok=0

if [ "$_mode" = "both" ] || [ "$_mode" = "services" ]; then
    if fw_boot_guard; then
        fw_apply_services_patch && _svc_ok=1
    fi
fi

# 实验：替换 oplus-services.jar（GT8 Pro 原版，含官方 Lively 灵动窗口全套类）
fw_apply_oplus_services_patch() {
    _p="$MODDIR/payload/oplus-services.jar"
    _t=/system/framework/oplus-services.jar
    [ -f "$_p" ] || { fw_log W "oplus-services: payload 缺失，跳过"; return 1; }
    [ -f "$MODDIR/oplus.off" ] && { fw_log I "oplus-services: 开关关闭，跳过"; return 1; }
    chmod 644 "$_p" 2>/dev/null || fw_log W "oplus-services: chmod 失败"
    chcon u:object_r:system_file:s0 "$_p" 2>/dev/null || fw_log W "oplus-services: chcon 失败"
    if ! mount -o bind "$_p" "$_t"; then
        fw_log E "oplus-services: bind 挂载失败"
        return 1
    fi
    fw_log I "oplus-services: bind ok $(md5sum "$_t" 2>/dev/null | cut -d' ' -f1) <- payload"
    return 0
}

# 独立自愈计数：一次起不来就本轮跳过（同样按 boot_id 去重）
fw_oplus_guard() {
    [ -f "$MODDIR/force" ] && { fw_log I "oplus_guard: force 模式，忽略自愈计数"; return 0; }
    _st=/data/adb/flexwin
    mkdir -p "$_st" 2>/dev/null
    _bid=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
    [ -z "$_bid" ] && _bid=unknown
    if [ "$(cat "$_st/oplus_seen" 2>/dev/null)" = "$_bid" ]; then
        fw_log I "oplus_guard: 同一次开机重复调用，跳过（本次已处理）"
        return 1
    fi
    echo "$_bid" > "$_st/oplus_seen"
    _cnt=$(( $(cat "$_st/oplus_try" 2>/dev/null || echo 0) + 1 ))
    echo "$_cnt" > "$_st/oplus_try"
    fw_log I "oplus_guard: 第 $_cnt 次尝试 (boot_id=$_bid)"
    if [ "$_cnt" -gt 1 ]; then
        fw_log E "oplus_guard: 上次尝试未正常开机，本轮跳过 oplus-services 挂载（清除 $_st/oplus_try 后恢复）"
        return 1
    fi
    return 0
}

if [ "$_mode" = "oplus" ] || [ "$_mode" = "both" ]; then
    if [ "$_svc_ok" = "1" ]; then
        if fw_oplus_guard; then
            fw_apply_oplus_services_patch
        fi
    else
        fw_log W "oplus-services: services 本次未挂载，跳过 oplus 挂载（避免 NoSuchMethodError）"
    fi
fi
fw_log I "post-fs-data: done"
