import re, sys, difflib

def invs(path, start, end):
    out = []
    method = ''
    for i, line in enumerate(open(path, encoding='utf-8', errors='replace'), 1):
        if i < start or i > end:
            continue
        s = line.strip()
        if s.startswith('.method'):
            method = s
        if s.startswith('invoke'):
            tgt = re.sub(r'^invoke-[a-z/0-9]+\s+\{[^}]*\},\s*', '', s)
            out.append(tgt)
    return out

a = invs(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
b = invs(sys.argv[4], int(sys.argv[5]), int(sys.argv[6]))
print('C17 invokes=%d DONOR invokes=%d' % (len(a), len(b)))
d = list(difflib.unified_diff(b, a, 'donor', 'c17', lineterm='', n=1))
print('\n'.join(d))
