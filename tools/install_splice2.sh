set -e
MOD=/data/adb/modules/flexwin_port
Z=/data/local/tmp/splice2_20261214.zip
rm -rf $MOD.new $MOD.old
mkdir -p $MOD.new
unzip -o -q $Z -d $MOD.new
mv $MOD $MOD.old
mv $MOD.new $MOD
rm -rf $MOD.old
rm -f $MOD/disable $MOD/update
rm -f /data/adb/flexwin_port/skip_mount
echo 0 > /data/adb/flexwin_port/boot_count
echo "--- installed ---"
grep -E 'version' $MOD/module.prop
md5sum $MOD/payload/framework/oplus-services.jar
ls -l /data/adb/flexwin_port/skip_mount 2>/dev/null || echo "skip_mount 已清除"
cat /data/adb/flexwin_port/boot_count