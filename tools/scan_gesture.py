# -*- coding: utf-8 -*-
import os
def scan(root,label):
    print("="*30,label)
    hits={}
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            t=open(p,encoding='utf-8',errors='replace').read()
            if 'GestureExclusion' in t or 'gestureExclusion' in t or 'SystemGestureExclusion' in t:
                n=t.count('GestureExclusion')+t.count('gestureExclusion')
                hits[f]=n
    for k,v in sorted(hits.items(),key=lambda x:-x[1])[:25]:
        print("  %-58s %d"%(k,v))
    print("  合计文件数:",len(hits))
scan(r"D:\灵动窗口_5200\work\donor_a16_c3","官方 A16")
scan(r"D:\灵动窗口_5200\work\c3_dep_20261214","移植 C17 classes3")