# -*- coding: utf-8 -*-
import os,re
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def scan(p):
    cls=None;ms={}
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if cls is None:
            m=CLS.match(s)
            if m: cls=m.group(1)
            continue
        if s.startswith('.method'):
            sig=s[7:].strip(); i=sig.find('('); k=sig[sig.rfind(' ',0,i)+1:].replace(' ','')
            ms[k]=re.search(r'\bprivate\b',sig) is not None
    return cls,ms
idx={};paths={}
for dp,_,fs in os.walk(C3):
    for f in fs:
        if f.endswith('.smali'):
            p=os.path.join(dp,f); c,m=scan(p)
            if c: idx[c]=m; paths[c]=p
print("类 %d"%len(idx))
bad=[]
for cls,p in paths.items():
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        m=re.match(r'invoke-(virtual|super)\s+\{[^}]*\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)',s)
        if not m: continue
        tc,nm,args,ret=m.group(2),m.group(3),m.group(4),m.group(5)
        t=idx.get(tc)
        if not t: continue
        k=nm+'('+args+')'+ret
        if k in t and t[k]: bad.append((cls,tc,nm,s[:120]))
print("virtual/super 调私有方法 %d 处"%len(bad))
seen=set()
for b in bad[:20]:
    key=(b[1],b[2])
    if key in seen: continue
    seen.add(key); print("   %-46s -> %-42s %s"%(b[0].split('/')[-1],b[1].split('/')[-1],b[2]))