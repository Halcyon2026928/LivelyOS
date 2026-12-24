# -*- coding: utf-8 -*-
import os,re,json,pickle
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
dn,c3,known=pickle.load(open(r"D:\灵动窗口_5200\work\struct_cache.pkl","rb"))
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
def head(p):
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if s.startswith('.super '): return s.split()[1]
        if s.startswith('.field') or s.startswith('.method'): break
    return None
def decls(p):
    r={}
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if s.startswith('.method'):
            sig=s[7:].strip(); i=sig.find('(')
            k=sig[sig.rfind(' ',0,i)+1:].replace(' ','')
            r.setdefault(k.split('(')[0]+'('+k.split('(')[1], sig)
    return r
bad=[]
for r in rep:
    p=os.path.join(C3,r['file'])
    sup=head(p); hops=0
    mine=decls(p)
    while sup and sup in known and hops<6:
        sp=os.path.join(C3,sup[1:-1]+'.smali')
        if not os.path.exists(sp): break
        sd=decls(sp)
        for k,sig in mine.items():
            if k in sd and re.search(r'\bfinal\b',sd[k]):
                bad.append((r['cls'],k,sd[k]))
        sup=head(sp); hops+=1
print("与父类 final 方法同名同参冲突 %d 处"%len(bad))
for b in bad[:10]: print("  ",b[0].split('/')[-1],b[1],'|',b[2])