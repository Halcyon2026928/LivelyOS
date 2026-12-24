#!/system/bin/sh
# 采样 WMS 焦点/输入目标，供坞窗输入法复现取证用
OUT=/data/local/tmp/imestate.txt
: > $OUT
while true; do
  TS=$(date +%H:%M:%S)
  {
    echo "== $TS"
    dumpsys window displays | grep -E 'mCurrentFocus|mFocusedApp|mImeInputTarget|mImeLayeringTarget'
    dumpsys input_method | grep -E 'mCurMethodId|mCurToken|mImeWindowVis|mInputShown|mCurClient' | head -6
  } >> $OUT
  sleep 1
done