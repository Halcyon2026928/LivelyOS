# -*- coding: utf-8 -*-
import re, sys, difflib

def norm(path, sig):
    lines = open(path, encoding='utf-8', errors='ignore').read().splitlines()
    # extract method
    start = None
    for i, l in enumerate(lines):
        if l.startswith('.method') and sig in l:
            start = i
            break
    if start is None:
        return None
    end = start
    while end < len(lines) and lines[end].strip() != '.end method':
        end += 1
    body = lines[start:end+1]
    regmap = {}
    out = []
    for l in body:
        s = l.strip()
        if not s or s.startswith('.line') or s.startswith('.local') or s.startswith('.param') \
           or s.startswith('.registers') or s.startswith('#') or s.startswith('.end') \
           or s.startswith('.method') or s.startswith('.prologue') or s.startswith('.annotation') \
           or s.startswith('.end annotation'):
            continue
        def repl(m):
            k = m.group(0)
            if k not in regmap:
                regmap[k] = 'r%d' % len(regmap)
            return regmap[k]
        s = re.sub(r'\b[pv]\d+\b', repl, s)
        # normalize labels
        s = re.sub(r':[A-Za-z0-9_]+', ':L', s)
        out.append(s)
    return out

a = norm(sys.argv[1], sys.argv[3])
b = norm(sys.argv[2], sys.argv[3])
print('C17 instrs=%d donor instrs=%d' % (len(a), len(b)))
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    n += 1
    print('--- %s c17[%d:%d] donor[%d:%d]' % (tag, i1, i2, j1, j2))
    for x in a[i1:i2]:
        print('  C: ' + x)
    for x in b[j1:j2]:
        print('  D: ' + x)
print('blocks=%d' % n)
