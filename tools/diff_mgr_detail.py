import difflib, sys, os

a = r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali'
b = r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali'
la = open(a, encoding='utf-8', errors='ignore').read().splitlines()
lb = open(b, encoding='utf-8', errors='ignore').read().splitlines()
sm = difflib.SequenceMatcher(None, la, lb)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    print('=== %s ours[%d:%d] theirs[%d:%d]' % (tag, i1+1, i2, j1+1, j2))
    for l in la[i1:i2][:14]: print('  - ' + l.strip()[:140])
    for l in lb[j1:j2][:14]: print('  + ' + l.strip()[:140])
