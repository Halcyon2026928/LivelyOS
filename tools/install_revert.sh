MOD=/data/adb/modules/flexwin_port
Z=/data/local/tmp/revert_20261214.zip
rm -rf $MOD.new $MOD.old
mkdir -p $MOD.new
unzip -o -q $Z -d $MOD.new || exit 11
ls $MOD.new | head -20
mv $MOD $MOD.old || exit 12
mv $MOD.new $MOD || exit 13
rm -rf $MOD.old
rm -f $MOD/disable $MOD/update
echo "--- installed ---"
cat $MOD/module.prop | grep -E 'version|id'
md5sum $MOD/payload/framework/oplus-services.jar $MOD/payload/framework/services.jar $MOD/payload/livelyport_rmx3820.apk
echo "--- system (未重启仍为旧) ---"
md5sum /system/framework/oplus-services.jar