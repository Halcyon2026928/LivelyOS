# -*- coding: utf-8 -*-
import os
for root,lab in ((r"D:\灵动窗口_5200\work\donor_a16_c3",'官方'),(r"D:\灵动窗口_5200\work\c3_dep_20261214",'C17')):
    print("="*20,lab)
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            L=open(p,encoding='utf-8',errors='replace').read().split('\n')
            cur=''
            for i,l in enumerate(L):
                s=l.strip()
                if s.startswith('.method'): cur=s
                if ('BackGesture' in s or 'backGesture' in s) and ('Flexible' in f or 'Float' in f or 'Zoom' in f or 'Gesture' in f or 'DisplayPolicy' in f):
                    print("  %-42s %-5d %-70s ← %s"%(f,i+1,s[:70],cur[7:80]))
                    break