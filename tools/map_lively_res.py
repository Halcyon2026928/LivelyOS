import json, re

ids = json.load(open('work/lively_res_ids.json', encoding='utf-8'))
allids = sorted({i for v in ids.values() for i in v})
print('total ids', len(allids))

# 解析 aapt2 dump resources 文本：resource 0x0c090453 layout/xxx
name_of = {}
cur_pkg = None
lines = open('work/donor_oplus_res.txt', encoding='utf-8', errors='ignore').read().splitlines()
pat = re.compile(r'^\s+resource (0x[0-9a-f]{8}) (\S+)')
for l in lines:
    m = pat.match(l)
    if m:
        name_of[int(m.group(1), 16)] = m.group(2)

missing = []
for i in allids:
    nm = name_of.get(i)
    if nm is None:
        missing.append(i)
print('resolved', len(allids) - len(missing), 'unresolved', len(missing))
print('\n%-12s %s' % ('id', 'name'))
for i in allids:
    print('0x%08x  %s' % (i, name_of.get(i, '<not in donor apk>')))
