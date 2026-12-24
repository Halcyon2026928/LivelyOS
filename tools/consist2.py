# -*- coding: utf-8 -*-
import os,re
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-(virtual|super|direct|static)(/range)?\s+\{([^}]*)\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
idx={}
for dp,_,fs in os.walk(C3):
    for f in fs:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f); cls=None; ms={}
        for ln in open(p,encoding='utf-8',errors='replace'):
            s=ln.strip()
            if cls is None:
                m=CLS.match(s)
                if m: cls=m.group(1)
                continue
            if s.startswith('.method'):
                sig=s[7:].strip(); j=sig.find('('); h=sig[:s.rfind(' ',0,j)]
                k=sig[sig.rfind(' ',0,j)+1:].replace(' ','')
                ms[k]=(('private' in h.split()),('static' in h.split()))
        if cls: idx[cls]=(ms,p)
a=b=c=0; samp=[]
for cls,(ms,p) in idx.items():
    for ln in open(p,encoding='utf-8',errors='replace'):
        m=CALL.match(ln.strip())
        if not m: continue
        op,tc,nm,args,ret=m.group(1),m.group(4),m.group(5),m.group(6),m.group(7)
        if nm in ('<init>','<clinit>'): continue
        if tc not in idx: continue
        k=nm+'('+args+')'+ret
        if k not in idx[tc][0]: continue
        priv,st=idx[tc][0][k]
        bad=False
        if op in ('virtual','super') and priv: a+=1; bad=True
        elif op=='direct' and not priv: b+=1; bad=True
        elif (op=='static')!=st: c+=1; bad=True
        if bad and len(samp)<5: samp.append(op+' '+cls.split('/')[-1]+'->'+nm)
print("virtual调私有=%d direct调非私有=%d static失配=%d"%(a,b,c))
for s in samp: print("  ",s)