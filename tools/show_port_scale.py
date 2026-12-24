# -*- coding: utf-8 -*-
import os
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskScaleManager.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
s=None
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'startGestureLeftOrRight' in l:
        s=i;break
print("方法: %s  行 %d"%(L[s].strip()[:130],s+1))
# 找 setSourceFrom 附近
for i in range(s,min(len(L),s+3000)):
    if 'setSourceFrom' in L[i]:
        for k in range(max(s,i-12),min(len(L),i+40)):
            print("%d| %s"%(k+1,L[k]))
        break