# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def methods(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out={}; i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip(); j=i; body=[]
            while j<len(L):
                body.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            out[sig]=body; i=j+1
        else: i+=1
    return out
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
for name in ("SystemGesturesPointerEventListenerExtImpl.smali","DisplayPolicyExtImpl.smali"):
    a=find(D,name); b=find(P,name)
    print("="*72); print(name)
    ma=methods(a); mb=methods(b)
    onlyd=[s for s in ma if s not in mb]
    onlyp=[s for s in mb if s not in ma]
    print("官方有移植无 %d 个:"%len(onlyd))
    for s in onlyd: print("   -",s[7:120])
    print("移植有官方无 %d 个:"%len(onlyp))
    for s in onlyp: print("   +",s[7:120])
    diff=[s for s in ma if s in mb and code(ma[s])!=code(mb[s])]
    print("同名实现不同 %d 个:"%len(diff))
    for s in diff[:25]: print("   ~",s[7:120])