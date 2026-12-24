import os, re

OUT = 'work/audit_lively4'
SM = 'work/c17_smali3/com/android/server/wm'

targets = {
    'FloatHandleController': os.path.join(SM, 'FloatHandleController.smali'),
    'FloatHandleView': os.path.join(SM, 'floathandle', 'FloatHandleView.smali'),
    'FloatHandleViewManager': os.path.join(SM, 'floathandle', 'FloatHandleViewManager.smali'),
    'OplusZoomSettingsObserver': os.path.join(SM, 'OplusZoomSettingsObserver.smali'),
    'FloatHandleInfo': os.path.join(SM, 'floathandle', 'FloatHandleInfo.smali'),
    'FlexibleWindowUtils': os.path.join(SM, 'FlexibleWindowUtils.smali'),
}

bodies = {}
for k, p in targets.items():
    bodies[k] = open(p, encoding='utf-8').read() if os.path.exists(p) else ''

pat = re.compile(r'Lcom/android/server/wm/(?:floathandle/)?(%s);->([A-Za-z0-9_$]+)(\([^)]*\)\S+)?' % '|'.join(targets.keys()))
refs = set()
for root, _, fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.smali'):
            continue
        t = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
        for m in pat.finditer(t):
            refs.add((m.group(1), m.group(2), m.group(3) or ''))

missing = []
for cls, name, sig in sorted(refs):
    body = bodies.get(cls, '')
    if sig:
        ok = name + sig in body
    else:
        ok = ('->%s:' % name in body) or ('"%s"' % name in body)
    if not ok:
        missing.append((cls, name, sig))

print('refs=%d missing=%d' % (len(refs), len(missing)))
for x in missing:
    print(x)
