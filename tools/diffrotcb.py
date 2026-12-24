# -*- coding: utf-8 -*-
import re
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FloatHandleController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
def methods(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out={}
    i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip()
            j=i
            body=[]
            while j<len(L):
                body.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            out[sig]=body
            i=j+1
        else: i+=1
    return out
d=methods(D); p=methods(P)
print("==== 官方含 Rotation 的方法 ====")
for k in d:
    if 'Rotation' in k: print("  ",k)
print("==== C17 含 Rotation 的方法 ====")
for k in p:
    if 'Rotation' in k: print("  ",k)
def code(b):
    return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
for k in d:
    if 'Rotation' in k:
        print("\n######## %s 官方 %d 行"%(k,len(code(d[k]))))
        for l in code(d[k])[:60]: print("   "+l)
        if k in p:
            print("   -- C17 是否一致:", code(d[k])==code(p[k]))