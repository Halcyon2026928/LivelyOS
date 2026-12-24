# -*- coding: utf-8 -*-
"""比对 donor(3820 realmeUI7) 与 C17 payload 里 floathandle/lively 相关类、方法完整性。"""
import io
import os
import re
import sys

DONOR = r'C:\Temp\lv5200sep\donor_op3'
C17 = [r'D:\灵动窗口_5200\work\c17_smali3', r'D:\灵动窗口_5200\work\smali4_cur']

KEY = re.compile(r'(floathandle/|FloatHandle|Lively|FlexibleFloat|FlexibleLively|OplusLively)')
CLS = re.compile(r'^\.class\s+(?:[\w\-]+\s+)*(L[^;]+;)\s*$')
MTH = re.compile(r'^\.method\s+(?:[\w\- ]*?)([\w<>\$]+)\((.*?)\)(.*)$')


def scan(root):
    out = {}
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith('.smali'):
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root).replace('\\', '/')
            if not KEY.search(rel):
                continue
            try:
                text = io.open(p, 'r', encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            cls = None
            ms = set()
            for line in text.splitlines():
                if cls is None and line.startswith('.class'):
                    cm = CLS.match(line.strip())
                    if cm:
                        cls = cm.group(1)
                elif line.startswith('.method'):
                    m = MTH.match(line)
                    if m:
                        ms.add(m.group(1) + '(' + m.group(2) + ')' + m.group(3).strip())
            if not cls:
                continue
            out.setdefault(cls, set()).update(ms)
    return out


d = scan(DONOR)
c = {}
for r in C17:
    for k, v in scan(r).items():
        c.setdefault(k, set()).update(v)

print('donor 类=%d 方法=%d' % (len(d), sum(len(v) for v in d.values())))
print('c17   类=%d 方法=%d' % (len(c), sum(len(v) for v in c.values())))

only_d = sorted(k for k in set(d) - set(c) if 'ExternalSyntheticLambda' not in k)
only_c = sorted(k for k in set(c) - set(d) if 'ExternalSyntheticLambda' not in k)
print('\n=== 仅 donor 有（C17 缺失的类）: %d ===' % len(only_d))
for k in only_d:
    print('  %s   methods=%d' % (k, len(d[k])))
print('\n=== 仅 C17 有: %d ===' % len(only_c))
for k in only_c:
    print('  %s' % k)

print('\n=== 共有类中 donor 有、C17 缺的方法 ===')
n = 0
for k in sorted(set(d) & set(c)):
    if 'ExternalSyntheticLambda' in k:
        continue
    miss = sorted(d[k] - c[k])
    if miss:
        n += 1
        print('\n[%s] 缺 %d / donor %d' % (k, len(miss), len(d[k])))
        for m in miss:
            print('    - %s' % m)
print('\n受影响类数: %d' % n)
