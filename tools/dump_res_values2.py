import re, sys

want = [int(x, 16) for x in [
 '0x0c040273','0x0c05015f','0x0c050162','0x0c060081','0x0c080140','0x0c080141','0x0c08014a',
 '0x0c02004d','0x0c02004e',
]]
want = set(want)
txt = open('work/donor_oplus_res.txt', encoding='utf-8', errors='ignore').read().splitlines()
cur = None
vals = {}
for l in txt:
    m = re.match(r'^\s+resource (0x[0-9a-f]{8}) (\S+)', l)
    if m:
        cur = int(m.group(1), 16)
        vals[cur] = {'name': m.group(2), 'entries': []}
        continue
    if cur in want:
        s = l.strip()
        if s:
            vals[cur]['entries'].append(s)
for i in sorted(want):
    d = vals.get(i)
    if not d: print('%08x NOTFOUND' % i); continue
    print('0x%08x %s' % (i, d['name']))
    for e in d['entries'][:6]:
        print('    ' + e[:160])
