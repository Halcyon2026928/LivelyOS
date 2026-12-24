# -*- coding: utf-8 -*-
"""第二版：按方法名比对（忽略签名），区分「连名字都没有」与「仅签名不同」。"""
import io
import os
import re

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
            rel = os.path.relpath(os.path.join(dirpath, fn), root).replace('\\', '/')
            if not KEY.search(rel):
                continue
            text = io.open(os.path.join(dirpath, fn), 'r', encoding='utf-8', errors='replace').read()
            cls = None
            sigs, names = set(), set()
            for line in text.splitlines():
                if cls is None and line.startswith('.class'):
                    m = CLS.match(line.strip())
                    if m:
                        cls = m.group(1)
                elif line.startswith('.method'):
                    m = MTH.match(line)
                    if m:
                        sigs.add(m.group(1) + '(' + m.group(2) + ')' + m.group(3).strip())
                        names.add(m.group(1))
            if cls:
                out.setdefault(cls, [set(), set()])
                out[cls][0] |= sigs
                out[cls][1] |= names
    return out


d = scan(DONOR)
c = {}
for r in C17:
    for k, v in scan(r).items():
        c.setdefault(k, [set(), set()])
        c[k][0] |= v[0]
        c[k][1] |= v[1]

R8 = re.compile(r'^(\$r8\$lambda\$|lambda\$|access\$|-?\$\$Nest\$)')
skip = lambda k: 'ExternalSyntheticLambda' in k

print('### 一、连方法名都不存在于 C17 的（排除 lambda / synthetic）\n')
for k in sorted(set(d) & set(c)):
    if skip(k):
        continue
    miss = sorted(n for n in d[k][1] - c[k][1] if not R8.match(n))
    if miss:
        print('[%s]  缺 %d / donor %d' % (k.split(';')[0].split('/')[-1], len(miss), len(d[k][1])))
        for n in miss:
            print('    - %s' % n)
        print()

print('\n### 二、方法名有、仅签名不同（多为版本差异，非缺失）\n')
for k in sorted(set(d) & set(c)):
    if skip(k):
        continue
    same = {n for n in d[k][1] & c[k][1] if not R8.match(n)}
    dsig = {s.split('(')[0]: s for s in d[k][0]}
    csig = {s.split('(')[0]: s for s in c[k][0]}
    diff = []
    for n in sorted(same):
        if dsig.get(n) and csig.get(n) and dsig[n] != csig[n]:
            diff.append((dsig[n], csig[n]))
    if diff:
        print('[%s]  %d 处' % (k.split(';')[0].split('/')[-1], len(diff)))
        for a, b in diff:
            print('    donor: %s' % a)
            print('    c17  : %s' % b)
        print()
