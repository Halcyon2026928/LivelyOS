# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
for dp,dn,fn in os.walk(root):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if 'MiniWindow' in s or 'mini_window' in s:
                print("%-42s %-6d %-88s ← %s"%(f,i+1,s[:88],cur[7:80]))