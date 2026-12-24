import re, sys, difflib

def seg(path, start):
    out = []
    started = False
    for i, line in enumerate(open(path, encoding='utf-8', errors='replace'), 1):
        if i < start:
            continue
        s = line.strip()
        if s.startswith('.end method'):
            break
        if not s or s.startswith('.line') or s.startswith('.param') or s.startswith('.local') or s.startswith('#'):
            continue
        s = re.sub(r'\bv\d+\b', 'V', s)
        s = re.sub(r'\bp\d+\b', 'P', s)
        out.append(s)
    return out

a = seg(sys.argv[1], int(sys.argv[2]))
b = seg(sys.argv[3], int(sys.argv[4]))
print('C17 lines=%d DONOR lines=%d' % (len(a), len(b)))
d = list(difflib.unified_diff(b, a, 'donor', 'c17', lineterm='', n=2))
print('diff hunk lines=%d' % len(d))
print('\n'.join(d))
