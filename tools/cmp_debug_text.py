import io, os

T = r'work\cmp_target'
O = r'work\cmp_ours'

diffs = []
for dp, _, fs in os.walk(T):
    for f in fs:
        if not f.endswith('.smali'):
            continue
        rel = os.path.relpath(os.path.join(dp, f), T)
        a = io.open(os.path.join(T, rel), encoding='utf-8').read().splitlines()
        b = io.open(os.path.join(O, rel), encoding='utf-8').read().splitlines()
        if a != b:
            # 找出第一个不同行
            i = 0
            while i < min(len(a), len(b)) and a[i] == b[i]:
                i += 1
            diffs.append((rel, i + 1, a[i] if i < len(a) else '<eof>', b[i] if i < len(b) else '<eof>'))
print('files differing (incl debug):', len(diffs))
for d in diffs[:12]:
    print(d)
