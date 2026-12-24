# -*- coding: utf-8 -*-
import os,collections
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def counts(root):
    c=collections.Counter()
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            try: t=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read()
            except: continue
            n=t.count('isLively')
            if n: c[f]=n
    return c
a=counts(D); b=counts(P)
print("文件 / 官方次数 / 移植次数  （仅列不一致的）")
for f in sorted(set(a)|set(b)):
    if a[f]!=b[f]: print("  %-60s %3d  %3d"%(f,a[f],b[f]))