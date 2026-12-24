# -*- coding: utf-8 -*-
import os,re,collections
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
SUP=re.compile(r'^\.super\s+(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-\w+(?:/range)?\s+\{[^}]*\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
FLD=re.compile(r'\b(?:i|s)get(?:-\w+)?\s+\S+,\s*\S+,\s*(L[\w/$]+;)->([\w$]+):(\S+)')
def scan(root):
    cls={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f); name=None; sup=None; ms={}; flds={}; lines=None
            L=open(p,encoding='utf-8',errors='replace').read().split('\n')
            for i,ln in enumerate(L):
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
                    ms[sig[sig.rfind(' ',0,j)+1:].replace(' ','')]=i
                elif s.startswith('.field'):
                    pp=s[6:].strip().split()
                    if pp:
                        nm=pp[-1].split(':')
                        if len(nm)==2: flds[nm[0]+':'+nm[1]]=i
            if name: cls[name]=[sup,set(ms),set(flds),p,L,ms,flds]
    return cls
def chain_has(port,name,k,field=False):
    n=0
    while name and name in port and n<15:
        if (k in port[name][2]) if field else (k in port[name][1]): return True
        name=port[name][0]; n+=1
    return False
def get_block(lines,start):
    out=[]
    for i in range(start,len(lines)):
        out.append(lines[i])
        if lines[i].strip()=='.end method': break
    return out
def copy_method(port,donor,t,k):
    if t not in donor: return "no-donor"
    d=donor[t][5]
    if k not in d: return "no-key"
    blk=get_block(donor[t][4],d[k])
    body="\n".join(blk)
    if 'invoke-super' in body and donor[t][0]!=port[t][0]: return "super-mismatch"
    body=body.replace('.method private','.method public',1) if False else body
    txt=open(port[t][3],encoding='utf-8').read().rstrip('\n')
    open(port[t][3],'w',encoding='utf-8').write(txt+"\n\n"+body+"\n")
    port[t][1].add(k); port[t][5][k]=len(port[t][4])
    return "ok"
rounds=0; added=[]
while rounds<4:
    port=scan(PORT); donor=scan(DONOR); rounds+=1
    miss=collections.defaultdict(set)
    for t,(sup,ms,fl,p,L,mm,ff,*_) in donor.items():
        if t not in port: continue
        for k in ms:
            if k.startswith('<') or chain_has(port,t,k): continue
            miss[t].add(k)
    ref=collections.defaultdict(list)
    for name,(sup,ms,fl,p,L,mm,ff,*_) in port.items():
        for ln in L:
            m=CALL.search(ln.strip())
            if not m: continue
            tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
            if nm.startswith('<'): continue
            k=nm+'('+args+')'+ret
            if tc in miss and k in miss[tc]: ref[(tc,k)].append(name)
    if not ref: print("第 %d 轮：无被引用的缺失方法"%rounds); break
    print("第 %d 轮：待补 %d 个"%(rounds,len(ref)))
    for (t,k) in list(ref):
        r=copy_method(port,donor,t,k)
        print("   %s %s -> %s"%(t.split('/')[-1],k[:60],r))
        if r=="ok": added.append((t,k))
print("共补入 %d 个方法"%len(added))