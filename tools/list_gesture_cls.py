# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
names=[]
for dp,dn,fn in os.walk(root):
    for f in fn:
        if f.endswith('.smali') and 'Gesture' in f:
            p=os.path.join(dp,f)
            t=open(p,encoding='utf-8',errors='replace').read()
            rel = any(k in t for k in ('ZoomWindow','Flexible','Lively','FloatHandle'))
            names.append((f,rel,os.path.getsize(p)))
print("含 Gesture 的文件共 %d 个，其中与灵动窗口相关的："%len(names))
for f,rel,sz in sorted(names):
    if rel: print("  %-60s %d"%(f,sz))