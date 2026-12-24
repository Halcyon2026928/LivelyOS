# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
BK=r"D:\灵动窗口_5200\work\backup\splice2_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
def decls(p):
    r=[]
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if s.startswith('.method'):
            sig=s[7:].strip(); i=sig.find('(')
            r.append((sig[sig.rfind(' ',0,i)+1:].replace(' ',''),sig))
    return r
fixed=[];total=0
for r in rep:
    cls=r['cls']; cur=os.path.join(C3,r['file']); bk=os.path.join(BK,r['file'])
    if not os.path.exists(bk): continue
    bkeys={k for k,_ in decls(bk)}
    add=[(k,sig) for k,sig in decls(cur) if k not in bkeys and k.split('(')[0] not in ('<init>','<clinit>')]
    if not add: continue
    names={k.split('(')[0] for k,_ in add}
    L=open(cur,encoding='utf-8',errors='replace').read().split('\n')
    out=[];n=0
    for ln in L:
        s=ln.strip()
        if s.startswith('invoke-direct'):
            m=re.search(r',\s*'+re.escape(cls)+r'->([\w$]+)\(',s)
            if m and m.group(1) in names:
                ln=re.sub(r'invoke-direct\b','invoke-virtual',ln,count=1); n+=1
        out.append(ln)
    if n:
        open(cur,'w',encoding='utf-8').write('\n'.join(out)); total+=n
        fixed.append((cls,n))
print("改写 invoke-direct -> invoke-virtual 共 %d 处，涉及 %d 个类"%(total,len(fixed)))
for f in fixed: print("  ",f[0].split('/')[-1],f[1])