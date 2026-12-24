# -*- coding: utf-8 -*-
"""把 12cards 备份里的 flexwinUpdateMapForAddLively 回填到当前 FloatHandleController，并恢复分流入口。"""
import io

src = r'D:\灵动窗口_5200\work\c17_smali3_12cards_20261213\com\android\server\wm\FloatHandleController.smali'
dst = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali'

S = io.open(src, encoding='utf-8', errors='ignore').read().splitlines()
st = None
for i, l in enumerate(S):
    if l.startswith('.method private static flexwinUpdateMapForAddLively'):
        st = i
        break
assert st is not None
en = st
while not S[en].startswith('.end method'):
    en += 1
block = S[st:en + 1]
print('block lines', len(block))

D = io.open(dst, encoding='utf-8', errors='ignore').read().splitlines()
mi = None
for i, l in enumerate(D):
    if l.startswith('.method private updateInfoMapForAdd('):
        mi = i
        break
print('insert method before line', mi + 1)
D = D[:mi] + block + [''] + D[mi:]

mi2 = None
for i, l in enumerate(D):
    if l.startswith('.method private updateInfoMapForAdd('):
        mi2 = i
        break
pi = None
for k in range(mi2, mi2 + 5):
    if '.param p1, "info"' in D[k]:
        pi = k
        break
print('param line', pi + 1)

byp = [
    '    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z',
    '',
    '    move-result v0',
    '',
    '    if-nez v0, :cond_a',
    '',
    '    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinUpdateMapForAddLively(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V',
    '',
    '    return-void',
    '',
]
D = D[:pi + 1] + byp + D[pi + 1:]
io.open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(D) + '\n')
print('done total', len(D))
