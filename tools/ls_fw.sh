#!/system/bin/sh
ls /system/framework/ | head -50
echo ====MATCH
ls /system/framework/ | grep -i oplus
echo ====PRODUCT
ls /my_product/framework/ 2>/dev/null | head -20
