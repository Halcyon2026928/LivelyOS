# -*- coding: utf-8 -*-
import collections
src=open(r"D:\灵动窗口_5200\tools\portmissing.py",encoding="utf-8").read().split("rounds=0")[0]
exec(src)
port=scan(PORT); donor=scan(DONOR)
miss=collections.defaultdict(set)
for t,(sup,ms,p,L,mm,ff,*_) in donor.items():
    if t not in port: continue
    for k in ms:
        if k.startswith('<') or chain_has(port,t,k): continue
        miss[t].add(k)
print("miss 类数",len(miss))
ref=collections.defaultdict(list)
for name,(sup,ms,p,L,mm,ff,*_) in port.items():
    print("DEBUG 首个类",name,"L类型",type(L),"长度",len(L)) if name.startswith('Lcom/android/server/wm/floathandle/FloatHandleViewManager;') else None
    for ln in L:
        m=CALL.search(ln.strip())
        if not m: continue
        tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
        if nm.startswith('<'): continue
        k=nm+'('+args+')'+ret
        if tc in miss and k in miss[tc]: ref[(tc,k)].append(name)
print("ref",len(ref))