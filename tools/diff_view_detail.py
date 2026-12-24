import difflib

a = r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleView.smali'
b = r'D:\灵动窗口_3820\build\base_fix\smali3\com\android\server\wm\floathandle\LivelyFloatHandleView.smali'
la = open(a, encoding='utf-8', errors='ignore').read().splitlines()
lb = open(b, encoding='utf-8', errors='ignore').read().splitlines()
sm = difflib.SequenceMatcher(None, la, lb)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    print('--- #%d %s ours[%d:%d] theirs[%d:%d]' % (n, tag, i1+1, i2, j1+1, j2))
    for l in la[i1:i2][:10]: print('  - ' + l.strip()[:130])
    for l in lb[j1:j2][:10]: print('  + ' + l.strip()[:130])
