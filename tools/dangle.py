# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
tot=0;detail=[]
for r in rep:
    cls=r['cls']; p=os.path.join(C3,r['file'])
    txt=open(p,encoding='utf-8',errors='replace').read()
    have=set()
    for m in re.finditer(r'(?m)^\.method\s+([^\n]*)',txt):
        sig=m.group(1).strip(); i=sig.find('(')
        have.add(sig[sig.rfind(' ',0,i)+1:].replace(' ',''))
    miss=set()
    for m in re.finditer(r'invoke-(?:static|virtual|super|direct)\s+\{[^}]*\},\s*'+re.escape(cls)+r'->([\w$<>]+)\(([^)]*)\)(\S+)',txt):
        k=m.group(1)+'('+m.group(2)+')'+m.group(3)
        if k not in have: miss.add(k)
    if miss: tot+=len(miss); detail.append((cls,len(miss),sorted(miss)[:3]))
detail.sort(key=lambda x:-x[1])
print("仍有悬空自身调用 %d 处，涉及 %d 个类"%(tot,len(detail)))
for d in detail[:10]: print("  %-52s %d  %s"%(d[0].split('/')[-1],d[1],d[2]))