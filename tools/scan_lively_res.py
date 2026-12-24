import os, re, json
from collections import Counter, defaultdict

OUT = 'work/audit_lively4'
pat = re.compile(r'const(?:/high16|/4|/16)?\s+v\d+,\s*(0x0?c[0-9a-fA-F]{6}|20[0-9]{7})')
cls_ids = defaultdict(set)
for root, _, fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.smali'):
            continue
        p = os.path.join(root, f)
        t = open(p, encoding='utf-8', errors='ignore').read()
        ids = set()
        for m in pat.finditer(t):
            v = m.group(1)
            n = int(v, 16) if v.startswith('0x') else int(v)
            if 0x0c000000 <= n <= 0x0cffffff:
                ids.add(n)
        if ids:
            cls_ids[f[:-6]] = ids

total = set()
for v in cls_ids.values():
    total |= v
print('classes with oplus res ids: %d' % len(cls_ids))
print('distinct ids: %d' % len(total))

print('\n=== top classes by id count ===')
for c, ids in sorted(cls_ids.items(), key=lambda kv: -len(kv[1]))[:15]:
    print('%3d  %s' % (len(ids), c))

json.dump({k: sorted(v) for k, v in cls_ids.items()}, open('work/lively_res_ids.json', 'w'), indent=0)
print('\nsaved -> work/lively_res_ids.json')
