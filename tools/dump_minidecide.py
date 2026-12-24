# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def body(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            return out
    return None
fp=find(D,'FlexibleTaskController.smali')
b=body(fp,'isGoIntoMiniWindow')
print("方法签名:",b[0])
for s in b[1:]:
    if s and not s.startswith(('.line','.local','.end local','.param','.registers','.prologue')): print("  "+s)
print("\n==== 官方谁调用 isGoIntoMiniWindow ====")
for dp,dn,fn in os.walk(D):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if 'isGoIntoMiniWindow' in s and 'invoke' in s:
                print("  %s:%d  ← %s"%(f,i+1,cur[:80]))