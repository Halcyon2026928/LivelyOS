# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
targets=['OplusGestureAnimationController.smali','OplusGestureAnimation.smali','OplusGestureFlexibleToSplitScreenManager.smali','FlexibleTaskController$FlexibleTaskInfoGesture.smali']
for name in targets:
    p=None
    for dp,dn,fn in os.walk(D):
        if name in fn: p=os.path.join(dp,name); break
    if not p: print("缺",name); continue
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    cur=''; seen=set()
    print("="*60,name)
    for i,l in enumerate(L):
        s=l.strip()
        if s.startswith('.method'): cur=s
        if any(k in s for k in ('ZoomWindow','zoomWindow','FloatHandle','Lively','Flexible')):
            if cur not in seen:
                seen.add(cur)
                print("  %-5d %-84s ← %s"%(i+1,s[:84],cur[7:95]))