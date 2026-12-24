# -*- coding: utf-8 -*-
import collections
exec(open(r"D:\灵动窗口_5200\tools\portmissing.py",encoding="utf-8").read().split("rounds=0")[0])
port=scan(PORT); donor=scan(DONOR)
miss=collections.defaultdict(set)
for t2,(sup,ms,p,L,mm,ff,*_) in donor.items():
    if t2 not in port: continue
    for k in ms:
        if k.startswith('<') or chain_has(port,t2,k): continue
        miss[t2].add(k)
t='Lcom/android/server/wm/floathandle/FloatHandleViewManager;'
sup,ms,fl,p,L,mm,ff=port[t]
n=0
for ln in L:
    m=CALL.search(ln.strip())
    if not m: continue
    tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
    if tc in miss and (nm+'('+args+')'+ret) in miss[tc]: n+=1
print("该类命中",n)
print("donor 中该类的 ms 是否 set:",type(donor[t][5]) if t in donor else "NA")
tot=0
for name,vals in port.items():
    Lx=vals[4]
    for ln in Lx:
        m=CALL.search(ln.strip())
        if not m: continue
        tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
        if nm.startswith('<'): continue
        if tc in miss and (nm+'('+args+')'+ret) in miss[tc]: tot+=1
print("全树命中",tot)