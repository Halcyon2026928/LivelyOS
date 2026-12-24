import difflib, os

pairs = [
 ('LivelyFloatHandleView.smali', r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleView.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleView.smali'),
 ('LivelyFloatHandleViewManager.smali',
  r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali'),
 ('Adapter.smali',
  r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter.smali'),
 ('MyAapter.smali',
  r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleView$MyAapter.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleView$MyAapter.smali'),
 ('PopAdapter.smali',
  r'work\audit_lively4\com\android\server\wm\floathandle\LivelyPopAdapter.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyPopAdapter.smali'),
 ('NotifHelper.smali',
  r'work\audit_lively4\com\android\server\wm\floathandle\LivelyNotificationHelper.smali',
  r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyNotificationHelper.smali'),
]

for name, a, b in pairs:
    if not (os.path.exists(a) and os.path.exists(b)):
        print('%-34s MISSING a=%s b=%s' % (name, os.path.exists(a), os.path.exists(b)))
        continue
    la = open(a, encoding='utf-8', errors='ignore').read().splitlines()
    lb = open(b, encoding='utf-8', errors='ignore').read().splitlines()
    sm = difflib.SequenceMatcher(None, la, lb)
    add = dele = rep = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'delete': dele += i2 - i1
        elif tag == 'insert': add += j2 - j1
        elif tag == 'replace': dele += i2 - i1; add += j2 - j1; rep += 1
    print('%-34s ours=%6d theirs=%6d  +%d/-%d  blocks=%d' % (name, len(la), len(lb), add, dele, rep))
