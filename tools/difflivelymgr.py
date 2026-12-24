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
rel=r"com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali"
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
fp=os.path.join(P,rel)
print("C17 是否存在该类:",os.path.exists(fp), os.path.exists(os.path.join(D,rel)))
d=methods(os.path.join(D,rel)); p=methods(fp) if os.path.exists(fp) else {}
ks=[k for k in d if 'onConfigurationChange' in k or 'Rotation' in k]
print("官方相关方法:",ks)
print("C17 有无:",[k for k in (p or {}) if ('onConfigurationChange' in k or 'Rotation' in k)])
for k in ks:
    a=code(d[k]); b=code(p.get(k,[])) if p else []
    print("\n######## %s 官方 %d 行 / C17 %d 行"%(k,len(a),len(b)))
    for l in a[:80]: print("  "+l)
    if a!=b and b:
        print("  ---- 差异 ----")
        for l in difflib.unified_diff(a,b,'donor','port',lineterm='',n=1): print("  "+l)