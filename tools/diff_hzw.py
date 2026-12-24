# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,sig):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig in l:
            out=[]; j=i
            while j<len(L):
                out.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            return out
f="FlexibleTaskController.smali"
a=meth(find(D,f),'hideZoomWindow(I)V'); b=meth(find(P,f),'hideZoomWindow(I)V')
ca=[x for x in a if x and not x.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
cb=[x for x in b if x and not x.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
print("官方 %d 行 / C17 %d 行"%(len(ca),len(cb)))
for l in difflib.unified_diff(ca,cb,'donor','port',lineterm='',n=3): print(l)