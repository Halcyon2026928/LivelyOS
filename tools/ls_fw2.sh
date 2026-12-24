#!/system/bin/sh
ls -l /system/framework/oplus/ 2>/dev/null | head -20
echo ====APKR
find /system/framework/oplus -maxdepth 2 -name "*.apk" 2>/dev/null | head -20
