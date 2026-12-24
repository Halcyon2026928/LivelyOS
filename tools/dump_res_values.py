import json, re

ids = json.load(open('work/lively_res_ids.json', encoding='utf-8'))
allids = sorted({i for v in ids.values() for i in v})

txt = open('work/donor_oplus_res.txt', encoding='utf-8', errors='ignore').read().splitlines()
want = set(allids)

cur = None
vals = {}
for l in txt:
    m = re.match(r'^\s+resource (0x[0-9a-f]{8}) (\S+)', l)
    if m:
        cur = int(m.group(1), 16)
        vals.setdefault(cur, {'name': m.group(2), 'entries': []})
        continue
    if cur is None:
        continue
    s = l.strip()
    if not s or s.startswith('resource '):
        continue
    if cur in want and (s.startswith('(') or '=' in s or s.startswith('"') or s[0].isdigit()):
        vals[cur]['entries'].append(s)

for i in allids:
    d = vals.get(i, {})
    ent = ' | '.join(d.get('entries', [])[:3])
    print('0x%08x %-46s %s' % (i, d.get('name', '?'), ent[:120]))
