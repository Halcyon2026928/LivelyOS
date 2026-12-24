# -*- coding: utf-8 -*-
import difflib,os
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def methods(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out=[]; i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip(); j=i; body=[]
            while j<len(L):
                body.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            out.append((sig,body)); i=j+1
        else: i+=1
    return out
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
for name in ("OplusZoomWindowManagerService.smali","OplusZoomWindowManagerService$$ExternalSyntheticLambda12.smali"):
    a=find(D,name); b=find(P,name)
    print("="*70); print(name,"官方",bool(a),"移植",bool(b))
    if not(a and b): continue
    ma=dict((s,c) for s,c in methods(a)); mb=dict((s,c) for s,c in methods(b))
    only_d=[s for s in ma if s not in mb]
    print("官方有移植无的方法: %d"%len(only_d))
    for s in only_d[:20]: print("   -",s[:110])
    diffcnt=0
    for s in ma:
        if s in mb:
            if code(ma[s])!=code(mb[s]):
                diffcnt+=1
                if diffcnt<=6:
                    print("   ~ 差异方法:",s[:100])
    print("同名但实现不同的方法数: %d"%diffcnt)