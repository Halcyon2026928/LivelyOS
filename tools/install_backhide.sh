set -e
MOD=/data/adb/modules/flexwin_port
rm -rf $MOD.new $MOD.old
mkdir -p $MOD.new
unzip -o -q /data/local/tmp/backhide_20261214.zip -d $MOD.new
mv $MOD $MOD.old
mv $MOD.new $MOD
rm -rf $MOD.old
rm -f $MOD/disable $MOD/update
rm -f /data/adb/flexwin_port/skip_mount
echo 0 > /data/adb/flexwin_port/boot_count
grep version $MOD/module.prop
md5sum $MOD/payload/framework/oplus-services.jar
sha256sum $MOD/payload/framework/services.jar
ls /data/adb/flexwin_port/skip_mount 2>/dev/null || echo SKIP_CLEARED