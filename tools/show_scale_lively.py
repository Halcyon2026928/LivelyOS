# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskScaleManager.smali"
L=open(D,encoding='utf-8',errors='replace').read().split('\n')
hits=[i for i,l in enumerate(L) if 'isLively' in l]
print("命中 %d 处"%len(hits))
for h in hits:
    # 找所属方法
    s=h
    while s>0 and not L[s].strip().startswith('.method'): s-=1
    print("\n########## 行 %d  所属方法: %s"%(h+1,L[s].strip()[:130]))
    for k in range(max(s,h-30),min(len(L),h+30)):
        print("%d| %s"%(k+1,L[k]))