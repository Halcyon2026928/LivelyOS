# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
for dp,dn,fn in os.walk(D):
    for f in fn:
        if not f.endswith('.smali'): continue
        if not any(k in f for k in ('Flexible','Float','Zoom','Lively')): continue
        L=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read().split('\n')
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method') and ('Back' in s) and ('lambda' not in s):
                print("%-50s %-6d %s"%(f,i+1,s[7:110]))