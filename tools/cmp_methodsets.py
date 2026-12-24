import io, os, re, sys

T = r'D:\灵动窗口_5200\work\cmp_target'
O = r'D:\灵动窗口_5200\work\c17_smali3'

def methods(p):
    s = io.open(p, encoding='utf-8').read()
    return set(re.findall(r'^\.method .+', s, re.M))

def classes(root):
    d = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.endswith('.smali'):
                rel = os.path.relpath(os.path.join(dp, f), root).replace('\\', '/')
                d[rel] = os.path.join(dp, f)
    return d

tc, oc = classes(T), classes(O)
print('class count target=%d ours=%d' % (len(tc), len(oc)))
print('only target:', sorted(set(tc) - set(oc))[:10])
print('only ours:', sorted(set(oc) - set(tc))[:10])

out = []
for rel in sorted(set(tc) & set(oc)):
    a, b = methods(tc[rel]), methods(oc[rel])
    if a != b:
        out.append((rel, sorted(a - b), sorted(b - a)))
print('classes with differing method sets: %d' % len(out))
for rel, gone, added in out[:30]:
    print('---', rel)
    for m in gone: print('   target-only:', m.strip())
    for m in added: print('   ours-only  :', m.strip())
io.open(r'D:\灵动窗口_5200\work\methodset_diff.txt', 'w', encoding='utf-8').write(
    '\n'.join('%s\n  T:%s\n  O:%s' % (r, g, a) for r, g, a in out))
