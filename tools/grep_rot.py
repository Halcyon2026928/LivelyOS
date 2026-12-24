# -*- coding: utf-8 -*-
import os,re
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
            if 'RotationTransition' in s or 'isRotationTransition' in s:
                print("%-46s %-5d %s"%(f,i+1,s[:110]))
                if s.startswith('invoke') or s.startswith('iget'):
                    print("         ↑ 所在方法: %s"%cur[:110])