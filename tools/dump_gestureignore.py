# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def dump(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            print(out[0])
            for s in out[1:]:
                if s and not s.startswith(('.line','.local','.end local','.param','.registers','.prologue')): print("  "+s)
            return
dump(find(D,'DisplayPolicyExtImpl.smali'),'updateAllowGestureIgnoreVisibility')
print("\n==== 官方调用点 ====")
for root,lab in ((D,'官方'),(P,'C17')):
    print("--",lab)
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            L=open(p,encoding='utf-8',errors='replace').read().split('\n')
            cur=''
            for i,l in enumerate(L):
                s=l.strip()
                if s.startswith('.method'): cur=s
                if 'updateAllowGestureIgnoreVisibility' in s and 'invoke' in s:
                    print("   %-40s %-5d ← %s"%(f,i+1,cur[7:90]))