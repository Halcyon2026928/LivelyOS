# -*- coding: utf-8 -*-
import re
def scan(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    cur=None; res=[]
    for i,l in enumerate(L):
        t=l.strip()
        if t.startswith('.method'): cur=t[7:110]
        if 'isLively' in t: res.append((cur,i+1,t[:90]))
    return res
for p,tag in [(r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali","官方"),
              (r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali","移植")]:
    r=scan(p)
    print("==== %s 共 %d 处"%(tag,len(r)))
    from collections import Counter
    c=Counter(x[0] for x in r)
    for k,v in c.items(): print("   %dx %s"%(v,k))