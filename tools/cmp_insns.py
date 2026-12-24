import io, os, re

T = r'work\cmp_target'
O = r'work\cmp_ours'

def norm(p):
    s = io.open(p, encoding='utf-8').read().splitlines()
    out = []
    for l in s:
        t = l.strip()
        if not t or t.startswith('#') or t.startswith('.line ') or t.startswith('.local') \
           or t.startswith('.end local') or t.startswith('.param') or t.startswith('.end param') \
           or t.startswith('.prologue') or t.startswith('.source') or t.startswith('.restart local'):
            continue
        out.append(t)
    return out

diff = []
count = 0
for dp, _, fs in os.walk(T):
    for f in fs:
        if not f.endswith('.smali'):
            continue
        rel = os.path.relpath(os.path.join(dp, f), T)
        a, b = norm(os.path.join(T, rel)), norm(os.path.join(O, rel))
        count += 1
        if a != b:
            diff.append(rel)
print('classes compared:', count, 'diff:', len(diff))
for r in diff[:10]:
    print(' -', r)
