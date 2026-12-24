# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and l.strip().endswith(key+'()V'):
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            return out
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
a=meth(find(D,'FlexibleTaskController.smali'),'onSwipeUPStart')
b=meth(find(P,'FlexibleTaskController.smali'),'onSwipeUPStart')
print("官方 %d 行 / C17 %d 行"%(len(code(a)),len(code(b))))
print("---- 官方 ----")
for l in code(a): print("  "+l)
print("\n---- 差异 ----")
for l in difflib.unified_diff(code(a),code(b),'donor','port',lineterm='',n=2): print("  "+l)