import os, re

DONOR = r'D:\gt8p\decompiledOplusServices5200\sources'
C17 = r'D:\灵动窗口_5200\work\c17_smali3'

def donor_classes(root):
    s = set()
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.java'):
                continue
            rel = os.path.relpath(os.path.join(dp, f), root)[:-5].replace(os.sep, '.')
            s.add(rel)
    return s

def c17_classes(root):
    s = set()
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'):
                continue
            p = os.path.join(dp, f)
            with open(p, encoding='utf-8', errors='ignore') as fh:
                head = fh.readline() + fh.readline() + fh.readline()
            m = re.search(r'\.class .*?(L.*?);', head)
            if m:
                s.add(m.group(1)[1:].replace('/', '.'))
    return s

d = donor_classes(DONOR)
c = c17_classes(C17)
d_top = {x for x in d if '$' not in x}
c_top = {x for x in c if '$' not in x}
print('donor java classes: %d (top %d)' % (len(d), len(d_top)))
print('c17 smali classes: %d (top %d)' % (len(c), len(c_top)))
print('overlap top: %d' % len(d_top & c_top))
print('donor-only top: %d' % len(d_top - c_top))
print('c17-only top: %d' % len(c_top - d_top))

don = sorted(d_top - c_top)
extra = sorted(c_top - d_top)
print('\n=== donor-only by package (top 15) ===')
from collections import Counter
for pkg, n in Counter('.'.join(x.split('.')[:-1]) for x in don).most_common(15):
    print('%5d  %s' % (n, pkg))
print('\n=== c17-only by package (top 15) ===')
for pkg, n in Counter('.'.join(x.split('.')[:-1]) for x in extra).most_common(15):
    print('%5d  %s' % (n, pkg))
