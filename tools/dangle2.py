# -*- coding: utf-8 -*-
import os,re,sys
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
SUP=re.compile(r'^\.super\s+(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-\w+(?:/range)?\s+\{[^}]*\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
FLD=re.compile(r'\b(?:i|s)get(?:-\w+)?\s+\S+,\s*\S+,\s*(L[\w/$]+;)->([\w$]+):(\S+)')
def scan(root,wantfields=True):
    cls={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f); name=None; sup=None; ms=set(); flds=set()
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
                elif s.startswith('.field'):
                    pp=s[6:].strip().split()
                    if pp:
                        nm=pp[-1].split(':')
                        if len(nm)==2: flds.add(nm[0]+':'+nm[1])
            if name: cls[name]=(sup,ms,flds,p)
    return cls
port=scan(PORT); donor=scan(DONOR)
print("port 类 %d, donor 类 %d"%(len(port),len(donor)))
def resolve(name,key,fld=False):
    seen=0
    while name and name in port and seen<12:
        sup,ms,flds,_=port[name]
        if (key in flds) if fld else (key in ms): return True
        name=sup; seen+=1
    return None
dang={}
for name,(sup,ms,flds,p) in port.items():
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        for m in CALL.finditer(s):
            tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4)
            if nm in ('<init>','<clinit>'): continue
            k=nm+'('+args+')'+ret
            if resolve(tc,k) is False:
                dang.setdefault((tc,k,'M'),0); dang[(tc,k,'M')]+=1
        for m in FLD.finditer(s):
            tc,nm,typ=m.group(1),m.group(2),m.group(3)
            k=nm+':'+typ
            if resolve(tc,k,True) is False:
                dang.setdefault((tc,k,'F'),0); dang[(tc,k,'F')]+=1
print("悬空引用 %d 条（去重）"%len(dang))
mm=[d for d in dang if d[2]=='M']; ff=[d for d in dang if d[2]=='F']
print("  方法 %d / 字段 %d"%(len(mm),len(ff)))
have=sum(1 for d in dang if d[0] in donor and (d[1] in donor[d[0]][1] if d[2]=='M' else d[1] in donor[d[0]][2]))
print("  其中 donor 有对应实现可搬：%d"%have)
import collections
c=collections.Counter(d[0].split('/')[-1].split('$')[0] for d in dang)
print("  涉及宿主类 Top12:", c.most_common(12))
for d in list(dang)[:15]: print("   ",d[2],d[0].split('/')[-1],"->",d[1], "donor有" if (d[0] in donor) else "")