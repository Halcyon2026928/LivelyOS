#!/system/bin/sh
echo "==== crash buffer ===="
logcat -d -b crash -t 200 2>/dev/null | grep -iE "lively|floathandle|system_server|Exception" | tail -40
echo "==== main buffer lively ===="
logcat -d -t 2000 2>/dev/null | grep -iE "LivelyFloatHandleView|FloatHandleViewManager|isSupporLively|showView|FloatHandleView " | tail -60
echo "==== dropbox recent ===="
ls -lt /data/system/dropbox/ | head -4
