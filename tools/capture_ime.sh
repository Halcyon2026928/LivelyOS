#!/system/bin/sh
# 后台采集：logcat + WMS 状态采样（脱离 adb shell 存活）
LOG=/data/local/tmp/imecap3.txt
ST=/data/local/tmp/imestate3.txt
: > $LOG
: > $ST
logcat -b main,system,events -v threadtime -s WindowManager:V InputMethodManagerService:V InputMethodManager:V InputDispatcher:V >> $LOG 2>&1 &
while true; do
  TS=$(date +%H:%M:%S)
  A=$(dumpsys window displays 2>/dev/null | grep -E 'mCurrentFocus|mFocusedApp|mImeInputTarget|mImeLayeringTarget')
  B=$(dumpsys input_method 2>/dev/null | grep -E 'mCurToken|mImeWindowVis|mInputShown' | head -3)
  echo "== $TS" >> $ST
  echo "$A" >> $ST
  echo "$B" >> $ST
  sleep 1
done