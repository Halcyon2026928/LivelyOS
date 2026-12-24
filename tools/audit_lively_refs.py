import os, re, subprocess, glob

DEX = 'work/out/flexwin_classes4.dex'
OUT = 'work/audit_lively4'
JAR = r'D:\灵动窗口ksu模块\tools\baksmali-3.0.10-fat.jar'

if not os.path.isdir(OUT):
    os.makedirs(OUT, exist_ok=True)
    subprocess.check_call(['java', '-jar', JAR, 'd', DEX, '-o', OUT])

mgrs = {
    'FloatHandleViewManager': open('work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali', encoding='utf-8').read(),
    'FloatHandleView': open('work/c17_smali3/com/android/server/wm/floathandle/FloatHandleView.smali', encoding='utf-8').read(),
}

refs = set()
pat = re.compile(r'Lcom/android/server/wm/floathandle/(FloatHandleViewManager|FloatHandleView);->([A-Za-z0-9_$]+)(\([^)]*\)\S+)?')
for root, _, fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.smali'):
            continue
        t = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
        for m in pat.finditer(t):
            refs.add((m.group(1), m.group(2), m.group(3) or ''))

missing = []
for cls, name, sig in sorted(refs):
    body = mgrs[cls]
    if sig:
        ok = ('\n.method' in body) and (name + sig in body)
    else:
        ok = ('->%s:' % name in body) or ('"%s"' % name in body)
    if not ok:
        missing.append((cls, name, sig))

print('refs=%d' % len(refs))
if missing:
    print('MISSING %d:' % len(missing))
    for x in missing:
        print(x)
else:
    print('ALL PRESENT')
