# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
hits={}
for dp,dn,fn in os.walk(root):
    for f in fn:
        if not f.endswith('.smali'): continue
        t=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read()
        n=t.count('MiniFloat')+t.count('miniFloat')+t.count('MiniWindows')+t.count('miniWindows')
        if n: hits[f]=n
for k,v in sorted(hits.items(),key=lambda x:-x[1])[:30]:
    print("%-60s %d"%(k,v))
print("文件数:",len(hits))