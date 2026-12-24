# -*- coding: utf-8 -*-
"""给 classes3 的 FlexibleCaptionView 补 donor 的 lively→defaultExpand 两方法
及其 lambda 依赖（classes4 的 FloatHandleController$5 会调用）。
lambda 类统一改名为 LambdaD<N>，逐指令照 donor。"""
import io, os, re

D = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FlexibleCaptionView.smali"
W = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
O = os.path.join(W, "FlexibleCaptionView.smali")
DB = os.path.dirname(D)
LAM = r'Lcom/android/server/wm/FlexibleCaptionView\$\$ExternalSyntheticLambda(\d+);'

dl = io.open(D, encoding='utf-8').read().splitlines()
raw = {}
i = 0
while i < len(dl):
    if dl[i].startswith('.method'):
        m = re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', dl[i])
        if m:
            j = i
            while '.end method' not in dl[j]:
                j += 1
            raw[(m.group(1), m.group(2), m.group(3))] = "\n".join(dl[i:j + 1])
        i = j + 1
    else:
        i += 1

ot = io.open(O, encoding='utf-8').read()
om = {(m.group(1), m.group(2), m.group(3)) for l in ot.splitlines() if l.startswith('.method')
      for m in [re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', l)] if m}

seeds = [('finishLivelyFloatToDefaultExpand', 'Lcom/android/server/wm/Task;', 'V'),
         ('prepareForLivelyFloatToDefaultExpand', '', 'V')]
todo, lams = set(), set()
changed = True
while changed:
    changed = False
    for s in seeds + list(todo):
        if s in om or s in todo:
            continue
        if s in raw:
            todo.add(s); changed = True
    for k in list(todo):
        for mm in re.finditer(r'Lcom/android/server/wm/FlexibleCaptionView;->([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s,\n]+)', raw[k]):
            kk = (mm.group(1), mm.group(2), mm.group(3))
            if kk in om or kk in todo: continue
            if kk in raw:
                todo.add(kk); changed = True
            else:
                print("  !! self ref missing:", kk)
        for n in {int(x) for x in re.findall(LAM, raw[k])}:
            if n not in lams:
                lams.add(n); changed = True
    for n in list(lams):
        p = os.path.join(DB, f"FlexibleCaptionView$$ExternalSyntheticLambda{n}.smali")
        txt = io.open(p, encoding='utf-8').read()
        for mm in re.finditer(r'Lcom/android/server/wm/FlexibleCaptionView;->([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s,\n]+)', txt):
            kk = (mm.group(1), mm.group(2), mm.group(3))
            if kk in om or kk in todo: continue
            if kk in raw:
                todo.add(kk); changed = True
            else:
                print("  !! lambda ref missing:", kk)

print("methods", len(todo), "lambdas", sorted(lams))

def rew(t):
    return re.sub(r'Lcom/android/server/wm/FlexibleCaptionView\$\$ExternalSyntheticLambda(\d+);',
                  r'Lcom/android/server/wm/FlexibleCaptionView$$ExternalSyntheticLambdaD\1;', t)

add = [rew(raw[k]) for k in sorted(todo)]
io.open(O, 'w', encoding='utf-8', newline='\n').write(ot.rstrip('\n') + '\n\n' + "\n\n".join(add) + '\n')
for n in sorted(lams):
    txt = io.open(os.path.join(DB, f"FlexibleCaptionView$$ExternalSyntheticLambda{n}.smali"), encoding='utf-8').read()
    txt = re.sub(r'FlexibleCaptionView\$\$ExternalSyntheticLambda(\d+)(?=[;\s])',
                 r'FlexibleCaptionView$$ExternalSyntheticLambdaD\1', txt)
    io.open(os.path.join(W, f"FlexibleCaptionView$$ExternalSyntheticLambdaD{n}.smali"), 'w',
            encoding='utf-8', newline='\n').write(txt)
print("wrote", len(lams), "lambda classes; new file lines:", len(io.open(O, encoding='utf-8').read().splitlines()))
