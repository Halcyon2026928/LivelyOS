# -*- coding: utf-8 -*-
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\BackNavigationControllerExtImpl.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'shouldSkipPredictBackAnimForFlexibleTask' in l:
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            print("%d| %s"%(j+1,L[j].rstrip())); j+=1
        print("--- 共 %d 行"%(j-i+1)); break