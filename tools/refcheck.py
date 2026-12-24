# -*- coding: utf-8 -*-
import os,re,json
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
OTHER=[r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
REF=re.compile(r'(L[\w/$]+;)->([\w$<>]+)(\(([^)]*)\)(\S+)|:(\S+))')
def parse(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    methods=set();fields=set();cur=False
    for ln in L:
        s=ln.strip()
        if cur:
            if s=='.end method': cur=False
            continue
        if s.startswith('.method'):
            sig=s[7:].strip(); i=sig.find('(')
            methods.add(sig[sig.rfind(' ',0,i)+1:].replace(' ',''))
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip()
            fields.add(nm+':'+typ)
    return methods,fields
idx={};paths={}
for root in [C3]+OTHER:
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f); cls=None
            with open(p,encoding='utf-8',errors='replace') as fh:
                for ln in fh:
                    s=ln.strip()
                    if cls is None:
                        m=CLS.match(s)
                        if m: cls=m.group(1)
                        continue
                    if s.startswith('.method') or s.startswith('.field'): break
            if cls and cls not in idx:
                idx[cls]=parse(p); paths[cls]=p
print("索引类 %d"%len(idx))
def ok(cls,name,args,ret,ftype):
    if cls not in idx: return True,None      # 非本jar类，交给框架，不校验
    ms,fs=idx[cls]
    if ftype is not None: return (name+':'+ftype in fs),('field %s->%s:%s'%(cls,name,ftype))
    key=name+'('+args.replace(' ','')+')'+ret if args else name+'()'+ret
    return (key in ms),('method %s->%s'%(cls,key))
# 抽样验证：官方 FlexibleTaskController.adjustFlexibleTask 的引用是否都能落地
dm,_=parse(os.path.join(DONOR,'com','android','server','wm','FlexibleTaskController.smali'))
sample=[k for k in dm if k.startswith('adjustFlexibleTask')]
for k in sample[:1]:
    body=open(os.path.join(DONOR,'com','android','server','wm','FlexibleTaskController.smali'),encoding='utf-8',errors='replace').read()
    i=body.find('.method '+k.split('(')[0])
    seg=body[i:i+20000]
    bad=set()
    for m in REF.finditer(seg[:seg.find('.end method')]):
        c,n,a,r,ft=m.group(1),m.group(2),m.group(4),m.group(5),m.group(6)
        good,why=ok(c,n,a,r,ft)
        if not good: bad.add(why)
    print(k,"无法落地引用:",len(bad))
    for b in list(bad)[:12]: print("   ",b)