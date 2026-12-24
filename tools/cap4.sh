#!/system/bin/sh
LOG=/data/local/tmp/cap4_ime.log
ST=/data/local/tmp/cap4_state.log
: > $LOG
: > $ST
logcat -b main,system -v threadtime -s WindowManager:V InputMethodManagerService:V InputMethodManager:V InputDispatcher:V WindowStateExtImpl:V >> $LOG 2>&1 &
while true; do
  TS=$(date +%H:%M:%S)
  A=$(dumpsys window displays 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp|mImeInputTarget|mImeLayeringTarget")
  B=$(dumpsys input_method 2>/dev/null | grep -E "mInputShown|mImeWindowVis" | head -2)
  echo "== $TS" >> $ST
  echo "$A" >> $ST
  echo "$B" >> $ST
  sleep 1
done
