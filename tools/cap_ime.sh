#!/system/bin/sh
LOG=/data/local/tmp/cap_ime.log
ST=/data/local/tmp/cap_state.log
: > $LOG
: > $ST
logcat -b main,system,events -v threadtime -s WindowManager:V InputMethodManagerService:V InputMethodManager:V InputDispatcher:V >> $LOG 2>&1 &
while true; do
  TS=$(date +%H:%M:%S)
  A=$(dumpsys window displays 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp|mImeInputTarget|mImeLayeringTarget")
  B=$(dumpsys input_method 2>/dev/null | grep -E "mCurToken|mImeWindowVis|mInputShown" | head -3)
  echo "== $TS" >> $ST
  echo "$A" >> $ST
  echo "$B" >> $ST
  sleep 1
done
