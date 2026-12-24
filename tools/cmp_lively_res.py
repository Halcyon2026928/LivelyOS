import json, re

ids = json.load(open('work/lively_res_ids.json', encoding='utf-8'))
allids = sorted({i for v in ids.values() for i in v})


def load(path):
    out = {}
    pat = re.compile(r'^\s+resource (0x[0-9a-f]{8}) (\S+)')
    for l in open(path, encoding='utf-8', errors='ignore'):
        m = pat.match(l)
        if m:
            out[int(m.group(1), 16)] = m.group(2)
    return out


donor = load('work/donor_oplus_res.txt')
c17 = load('work/c17_oplus_res.txt')
c17_by_name = {v: k for k, v in c17.items()}

print('%-11s %-46s %s' % ('donor id', 'name', 'c17 id'))
hit = miss = 0
miss_list = []
for i in allids:
    nm = donor.get(i, '?')
    c = c17_by_name.get(nm)
    print('0x%08x %-46s %s' % (i, nm, ('0x%08x' % c) if c else 'MISSING'))
    if c:
        hit += 1
    else:
        miss += 1
        miss_list.append(nm)
print('\nhit=%d miss=%d' % (hit, miss))
print('missing:', miss_list)
