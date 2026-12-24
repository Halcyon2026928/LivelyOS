# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
p=find(D,"FlexibleTaskController.smali")
L=open(p,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'isNeedHideMultiFlexibleTask' in l:
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            print("%d| %s"%(j+1,L[j].strip())); j+=1
        print("--- 共 %d 行"%(j-i+1))
        break