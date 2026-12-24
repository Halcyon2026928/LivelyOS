# -*- coding: utf-8 -*-
import os,re
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def scan(p):
    cls=None;ms={}
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    cur=None;sig=''
    for ln in L:
        s=ln.strip()
        if cls is None:
            m=CLS.match(s)
            if m: cls=m.group(1)
            continue
        if s.startswith('.method'):
            sig=s[7:].strip(); i=sig.find('('); k=sig[sig.rfind(' ',0,i)+1:].replace(' ','')
            ms[k]=(not re.search(r'\bprivate\b',sig), bool(re.search(r'\bstatic\b',sig)))
    return cls,ms
idx={};paths={}
for dp,_,fs in os.walk(C3):
    for f in fs:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f); cls,ms=scan(p)
        if cls: idx[cls]=ms; paths[cls]=p
print("类 %d"%len(idx))
tot_d=0;tot_s=0;cls_changed=0;warn=[]
for cls,p in paths.items():
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    ch=False;n=0
    for i,ln in enumerate(L):
        s=ln.strip()
        m=re.match(r'invoke-(direct|static)\s+(\{[^}]*\}),\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)',s)
        if not m: continue
        op,regs,tc,nm,args,ret=m.groups()
        if nm in ('<init>','<clinit>'): continue
        t=idx.get(tc)
        if not t: continue
        k=nm+'('+args+')'+ret
        if k not in t: continue
        notpriv,isstatic=t[k]
        if op=='direct' and notpriv:
            L[i]=ln.replace('invoke-direct','invoke-virtual',1); ch=True; n+=1; tot_d+=1
        elif op=='static' and not isstatic:
            warn.append((cls.split('/')[-1],nm)); tot_s+=1
    if ch:
        open(p,'w',encoding='utf-8').write('\n'.join(L)); cls_changed+=1
print("direct->virtual %d 处（%d 类）；static 调非静态 %d 处"%(tot_d,cls_changed,tot_s))
for w in warn[:10]: print("   ",w)