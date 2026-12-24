# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            return out
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
a=meth(find(D,'FlexibleTaskController.smali'),'lambda$onSwipeUPStart$103')
b=meth(find(P,'FlexibleTaskController.smali'),'lambda$onSwipeUPStart$103')
print("官方 lambda 行数:",len(code(a))," C17:",len(code(b)) if b else 0)
print("---- 官方 ----")
for l in code(a): print("  "+l)
if b and code(a)!=code(b):
    print("---- 差异 ----")
    for l in difflib.unified_diff(code(a),code(b),'donor','port',lineterm='',n=1): print("  "+l)
print("\n==== onSwipeUP 相关方法（官方）====")
for root,lab in ((D,'官方'),(P,'C17')):
    print("--",lab)
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            for l in open(p,encoding='utf-8',errors='replace').read().split('\n'):
                s=l.strip()
                if s.startswith('.method') and 'SwipeUP' in s:
                    print("   %-40s %s"%(f,s[:90]))