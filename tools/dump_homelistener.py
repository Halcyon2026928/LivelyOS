# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
for root,lab in ((D,'官方'),(P,'C17')):
    p=find(root,'OplusZoomWindowManagerService$$ExternalSyntheticLambda12.smali')
    print("="*30,lab,p is not None)
    if not p: continue
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    for l in L:
        s=l.strip()
        if s and not s.startswith(('.line','.local','.end local','.param','.registers','.prologue','#','.class','.super','.source','.field','.implements')):
            print("  "+s)
print("\n==== 官方 setOnHomeTransitionListener 的调用者 ====")
for dp,dn,fn in os.walk(D):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if 'setOnHomeTransitionListener' in s and 'invoke' in s:
                print("  %-40s %-5d ← %s"%(f,i+1,cur[7:90]))