# -*- utf-8 -*-
import io, re
p = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
lines = io.open(p, encoding='utf-8').read().splitlines()

def show_method(sig, limit=120):
    start = None
    for i, l in enumerate(lines):
        if l.startswith(sig):
            start = i
            break
    if start is None:
        print('NOT FOUND', sig)
        return
    end = start
    while end < len(lines) and lines[end] != '.end method':
        end += 1
    print('=== %s  [%d..%d] %d lines' % (sig, start, end, end - start))
    for l in lines[start:min(end + 1, start + limit)]:
        print(l)
    print()

show_method('.method public dispatchLivelyStateChange(')
