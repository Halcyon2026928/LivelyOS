# -*- coding: utf-8 -*-
"""列出 smali 文件里某 API 调用点所属方法，便于跨版本对照"""
import io, re, sys

def owner_methods(path, api):
    lines = io.open(path, encoding='utf-8', errors='replace').read().splitlines()
    cur = None
    out = []
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('.method'):
            cur = (i, s)
        if api in s and 'invoke' in s:
            out.append((i, cur[0] if cur else 0, cur[1] if cur else '?', s))
    return out

def main():
    api = sys.argv[1]
    for p in sys.argv[2:]:
        print('==== ' + p)
        for ln, mstart, msig, s in owner_methods(p, api):
            print('  line %-7d method@%-7d %s' % (ln, mstart, msig))
            print('      ' + s)

main()