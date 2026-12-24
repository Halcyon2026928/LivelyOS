# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
seen=set()
for dp,dn,fn in os.walk(root):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            for kw in ('GoHome','goHome','isHomeType','TYPE_HOME','HomeTransition'):
                if kw in s:
                    k=(f,cur)
                    if k in seen: break
                    seen.add(k)
                    print("%-40s %-6d %-70s ← %s"%(f,i+1,s[:70],cur[7:90]))
                    break