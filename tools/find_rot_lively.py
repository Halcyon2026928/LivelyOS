# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
for dp,dn,fn in os.walk(root):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=None; body=[]; sig=''
        def check(sig,body,f):
            t='\n'.join(body)
            rot = ('Rotation' in t) or ('rotate' in t.lower())
            liv = ('Lively' in t) or ('lively' in t)
            coll = ('collapse' in t) or ('Collapse' in t) or ('minimize' in t)
            if rot and liv:
                print("%-40s %s"%(f,sig[:120]))
                if coll: print("        ↑ 同时含 collapse/minimize")
        for l in L:
            s=l.strip()
            if s.startswith('.method'):
                if cur is not None: check(sig,body,f)
                cur=True; sig=s; body=[]
            elif s=='.end method' and cur is not None:
                check(sig,body,f); cur=None
            elif cur is not None: body.append(s)
        if cur: check(sig,body,f)