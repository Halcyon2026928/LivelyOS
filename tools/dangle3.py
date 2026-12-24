# -*- coding: utf-8 -*-
import os,re,collections
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
SUP=re.compile(r'^\.super\s+(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-\w+(?:/range)?\s+\{[^}]*\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
def scan(root):
    cls={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f); name=None; sup=None; ms=set()
            for ln in open(p,encoding='utf-8',errors='replace'):
                s=ln.strip()
                if name is None:
                    m=CLS.match(s)
                    if m: name=m.group(1)
                    continue
                if sup is None:
                    m=SUP.match(s)
                    if m: sup=m.group(1)
                if s.startswith('.method'):
                    sig=s[7:].strip(); j=sig.find('(')
                    ms.add(sig[sig.rfind(' ',0,j)+1:].replace(' ',''))
            if name: cls[name]=[sup,ms,p]
    return cls
port=scan(PORT); donor=scan(DONOR)
def in_chain(name,k):
    n=0
    while name and name in port and n<15:
        if k in port[name][1]: return True
        name=port[name][0]; n+=1
    return False
miss=collections.defaultdict(set)
for t,(sup,ms,p) in donor.items():
    if t not in port: continue
    for k in ms:
        if k.startswith('<'): continue
        if in_chain(t,k): continue
        miss[t].add(k)
print("donor 有、port 缺（含继承链）的方法：%d 个类 / %d 个方法"%(len(miss),sum(len(v) for v in miss.values())))
# 找被 port 代码引用的
ref=collections.defaultdict(list)
for name,(sup,ms,p) in port.items():
    for ln in open(p,encoding='utf-8',errors='replace'):
        m=CALL.search(ln.strip())
        if not m: continue
        tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
        if nm.startswith('<'): continue
        k=nm+'('+args+')'+ret
        if tc in miss and k in miss[tc]:
            ref[(tc,k)].append(name)
print("被实际引用的缺失方法：%d 个"%(len(ref)))
byc=collections.Counter(t.split('/')[-1] for t,k in ref)
print("宿主类 Top15:",byc.most_common(15))
for (t,k),v in list(ref.items())[:20]:
    print("  %-42s %-52s 调用方%d个"%(t.split('/')[-1],k[:50],len(v)))
with open(r"D:\灵动窗口_5200\work\missing_methods.txt","w",encoding="utf-8") as f:
    for (t,k),v in sorted(ref.items()):
        f.write("%s\t%s\t%s\n"%(t,k,";".join(sorted(set(v))[:5])))