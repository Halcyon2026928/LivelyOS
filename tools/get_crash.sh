#!/system/bin/sh
ls -lt /data/system/dropbox/ | head -8
F=$(ls -t /data/system/dropbox/system_server_crash*.txt 2>/dev/null | head -1)
echo "FILE=$F"
sed -n '1,70p' "$F"
