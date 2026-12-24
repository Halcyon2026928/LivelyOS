import os, re, glob

S = r'D:\灵动窗口_3820\build\_cmp0309\new\com\android\server\wm\floathandle'
D = r'D:\灵动窗口_5200\work\audit_lively4\com\android\server\wm\floathandle'
C3 = r'D:\灵动窗口_5200\work\c17_smali3'

have = {os.path.basename(p)[:-6] for p in glob.glob(os.path.join(D, '*.smali'))}
have3 = {os.path.basename(p)[:-6] for p in glob.glob(os.path.join(C3, '**', '*.smali'), recursive=True)}
src = {os.path.basename(p)[:-6] for p in glob.glob(os.path.join(S, '*.smali'))}

need = sorted(src - have)
print('3820 classes not in C17 classes4 tree (%d):' % len(need))
for n in need:
    print('  ', n, '(c3 exist)' if n in have3 else '')

# 引用检查：目标 6 个类里引用了哪些 floathandle 类
targets = ['LivelyUi', 'LivelyFloatHandleView', 'LivelyFloatHandleView$FloatHandleRecyclerBaseViewHolder',
           'LivelyFloatHandleView$MyAapter', 'LivelyNotificationHelper', 'LivelyPopAdapter']
refs = set()
for t in targets:
    p = os.path.join(S, t + '.smali')
    c = open(p, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'Lcom/android/server/wm/floathandle/([A-Za-z0-9_$]+);', c):
        refs.add(m.group(1))
missing = sorted(r for r in refs if r not in have and r not in have3)
print('\nfloathandle refs missing everywhere (%d):' % len(missing))
for m in missing:
    print('  ', m, '(in 3820)' if m in src else '(NOT in 3820 either)')
