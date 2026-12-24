# -*- coding: utf-8 -*-
import io, re, sys, difflib

def read(p):
    with io.open(p, 'r', encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')

def get_method(text, sig):
    lines = text.split('\n')
    s = None
    for i, l in enumerate(lines):
        if l.startswith('.method') and sig in l:
            s = i
            break
    if s is None:
        return None
    e = s
    for j in range(s, len(lines)):
        if lines[j].strip() == '.end method':
            e = j
            break
    body = []
    for l in lines[s:e+1]:
        t = l.strip()
        if t.startswith('.line') or t.startswith('.local') or t.startswith('.end local') or t.startswith('.restart local') or t.startswith('.param') or t == '':
            continue
        body.append(t)
    return body

a_path = sys.argv[1]
b_path = sys.argv[2]
sig = sys.argv[3]
a = get_method(read(a_path), sig)
b = get_method(read(b_path), sig)
if a is None or b is None:
    print('NOTFOUND', a is None, b is None)
    raise SystemExit
print('C17 lines=%d donor lines=%d' % (len(a), len(b)))
d = list(difflib.unified_diff(a, b, fromfile='C17', tofile='DONOR', lineterm='', n=1))
if not d:
    print('IDENTICAL')
else:
    for l in d:
        print(l)
