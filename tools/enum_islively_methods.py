# -*- coding: utf-8 -*-
# 枚举官方法树里所有 isLively 所在方法与次数
import os, re, sys, io

ROOT = sys.argv[1] if len(sys.argv) > 1 else r'D:\灵动窗口_5200\work\donor_a16_c3'
res = []
for dirpath, _, files in os.walk(ROOT):
    for fn in files:
        if not fn.endswith('.smali'):
            continue
        p = os.path.join(dirpath, fn)
        with io.open(p, 'r', encoding='utf-8', errors='ignore') as fh:
            lines = fh.read().split('\n')
        if not any('isLively' in l for l in lines):
            continue
        cur = '<none>'
        cnt = {}
        for l in lines:
            m = re.match(r'^\.method\s+(.*)$', l)
            if m:
                cur = m.group(1).strip()
            if 'isLively' in l:
                cnt[cur] = cnt.get(cur, 0) + 1
        for k, v in cnt.items():
            res.append((os.path.relpath(p, ROOT), k, v))

for p, m, v in sorted(res):
    print('%s | %d | %s' % (p, v, m))