# -*- coding: utf-8 -*-
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FloatHandleController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
def listm(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    return [l.strip() for l in L if l.strip().startswith('.method') and 'onConfigurationChange' in l]
print("官方:",listm(D))
print("C17 :",listm(P))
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
    return []
for key in [ 'lambda$onConfigurationChange$' ]:
    for l in body(D,key):
        if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue')): print("  "+l)
print("==== L14 类 ====")
import os
c=os.path.join(r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm","FloatHandleController$$ExternalSyntheticLambda14.smali")
print(open(c,encoding='utf-8',errors='replace').read()[:1600])