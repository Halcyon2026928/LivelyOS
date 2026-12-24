#!/system/bin/sh
for d in /system/framework /system_ext/framework /product/framework /my_product/framework /my_stock/framework /my_heytap/framework; do
  echo "== $d"
  ls "$d" 2>/dev/null | grep -i -E "res|oplus" | head -10
done
echo "== find apk named *res*.apk"
find /system /system_ext /product /my_product /my_stock -maxdepth 4 -name "*res*.apk" 2>/dev/null | head -20
