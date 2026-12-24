import re

groups = {
 'id': ['02004d','02004e','0200de','0200e1','0200e2','0200e3','0200e4','0200e5','0200e6','0200e7','0200e9','0200ea','0200eb'],
 'string': ['040270','040271','040272','040273','040274','040277','040278','040279','04027a'],
 'dimen': ['050159','05015a','05015b','05015c','05015f','050160','050162','050163','050164','050165','050169'],
 'color': ['060081','060082','060083','060084','060085'],
 'drawable': ['080140','080141','080144','080146','080148','08014a'],
 'layout': ['090452','090453','090454'],
}
tm = {'id': '02', 'string': '04', 'dimen': '05', 'color': '06', 'drawable': '08', 'layout': '09'}
want = {}
for t, es in groups.items():
    for e in es:
        want[int('0x0c' + e, 16)] = True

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
        if s: vals[cur]['entries'].append(s)

for i in sorted(want):
    d = vals.get(i)
    if not d:
        print('0x%08x NOTFOUND' % i); continue
    zn = [e for e in d['entries'] if e.startswith('(zh-rCN)')]
    df = [e for e in d['entries'] if e.startswith('()')]
    print('0x%08x %-50s DEF=%s | ZH=%s' % (i, d['name'], (df[0] if df else '')[:60], (zn[0] if zn else '')[:60]))

