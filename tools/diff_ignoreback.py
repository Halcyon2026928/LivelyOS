# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meths(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    res=[]; i=0
    while i<len(L):
        if L[i].strip().startswith('.method') and key in L[i]:
            sig=L[i].strip(); j=i; out=[]
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            res.append((sig,out)); i=j+1
        else: i+=1
    return res
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
for fname,key in (("OplusZoomWindowManagerService.smali","shouldIgnoreBackKeyEvent"),("FlexibleWindowManagerService.smali","shouldIgnoreBackKeyEvent"),("FloatHandleController.smali","exitFlexibleTaskWindowToBackWithNoAnim")):
    a=meths(find(D,fname),key); b=meths(find(P,fname),key)
    print("="*66); print(fname,key,"官方",len(a),"个 / C17",len(b),"个")
    for sa,ba in a:
        match=[bb for sb,bb in b if sb==sa]
        print(" %s  官方%d行"%(sa[7:100],len(code(ba))))
        if not match:
            print("   → C17 缺失")
        elif code(ba)!=code(match[0]):
            print("   → 实现不同")
            for l in list(difflib.unified_diff(code(ba),code(match[0]),'donor','port',lineterm='',n=0))[:30]: print("     "+l)
        else: print("   → 一致")