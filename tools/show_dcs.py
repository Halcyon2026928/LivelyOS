# -*- coding: utf-8 -*-
import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
p=None
for dp,dn,fn in os.walk(root):
    if 'OplusFlexibleDCSManager.smali' in fn: p=os.path.join(dp,'OplusFlexibleDCSManager.smali')
print(p)
L=open(p,encoding='utf-8',errors='replace').read().split('\n')
cur=''
for i,l in enumerate(L):
    s=l.strip()
    if s.startswith('.method'): cur=s
    if 'MiniFloat' in s or 'miniFloat' in s:
        print("%-5d %-92s  ← %s"%(i+1,s[:92],cur[:70]))