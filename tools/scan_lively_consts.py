import os, re, glob, json

base = r'work\audit_lively4\com\android\server\wm\floathandle'
files = sorted(glob.glob(os.path.join(base, 'LivelyFloatHandleView*.smali'))) + \
        sorted(glob.glob(os.path.join(base, 'LivelyPopAdapter*.smali')))
print('files:', len(files))
allc = {}
for f in files:
    c = open(f, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'0xc[0-9a-f]{6}\b', c):
        h = m.group(0)
        allc.setdefault(h, set()).add(os.path.basename(f))
print('unique consts:', len(allc))

# our supported set
supported = set()
groups = {
 '02': ['02004d','02004e','0200de','0200e1','0200e2','0200e3','0200e4','0200e5','0200e6','0200e7','0200e9','0200ea','0200eb'],
 '04': ['040270','040271','040272','040273','040274','040277','040278','040279','04027a'],
 '05': ['050159','05015a','05015b','05015c','05015f','050160','050162','050163','050164','050165','050169'],
 '06': ['060081','060082','060083','060084','060085'],
 '08': ['080140','080141','080144','080146','080148','08014a'],
 '09': ['090452','090453','090454'],
}
for t, es in groups.items():
    for e in es:
        supported.add('0xc' + e)

miss = sorted(k for k in allc if k not in supported)
print('\nMISSING (%d):' % len(miss))
for k in miss:
    print('  %s  %s' % (k, ', '.join(sorted(allc[k]))[:100]))
print('\nOK count:', len([k for k in allc if k in supported]))
json.dump({k: sorted(v) for k, v in allc.items()}, open('work/lively_consts.json','w'), ensure_ascii=False, indent=1)


