# -*- coding: utf-8 -*-
import difflib,os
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
rel=r"com\android\server\wm\floathandle\FloatHandleViewManager.smali"
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
d=methods(os.path.join(D,rel)); p=methods(os.path.join(P,rel))
ks=[k for k in d if 'onConfigurationChange' in k]
print("官方:",ks)
print("C17 :",[k for k in p if 'onConfigurationChange' in k])
for k in ks:
    a=code(d[k]); b=code(p.get(k,[]))
    print("\n######## %s  官方 %d 行 / C17 %d 行"%(k,len(a),len(b)))
    print("---- 官方全文 ----")
    for l in a: print("  "+l)
    print("---- 差异 ----" if a!=b else "---- 一致 ----")
    if a!=b:
        for l in difflib.unified_diff(a,b,'donor','port',lineterm='',n=1): print("  "+l)