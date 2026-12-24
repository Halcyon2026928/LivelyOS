# -*- coding: utf-8 -*-
import os,re
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-(virtual|super|direct)\s+(\{[^}]*\}),\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
def build():
    idx={};paths={}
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
                    sig=s[7:].strip(); i=sig.find('('); k=sig[sig.rfind(' ',0,i)+1:].replace(' ','')
                    ms[k]=(('private' in sig.split('(')[0].split()),('static' in sig.split('(')[0].split()))
            if cls: idx[cls]=ms; paths[cls]=p
    return idx,paths
def set_public(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n'); ch=False
    for i,ln in enumerate(L):
        s=ln.strip()
        if not s.startswith('.method'): continue
        sig=s[7:].strip(); j=sig.find('('); k=sig[sig.rfind(' ',0,j)+1:].replace(' ','')
        if k!=key: continue
        head,rest=sig.split('(',1)
        if 'private' not in head.split(): continue
        parts=head.split(); parts=[x for x in parts if x!='private']; parts.append('public')
        L[i]='.method '+' '.join(parts)+'('+rest; ch=True; break
    if ch: open(path,'w',encoding='utf-8').write('\n'.join(L))
    return ch
tot_pub=0;tot_dir=0
for rnd in range(6):
    idx,paths=build()
    pub=0;dire=0
    for cls,p in list(paths.items()):
        orig=open(p,encoding='utf-8',errors='replace').read(); new=orig
        for m in CALL.finditer(orig):
            op,tc,nm,args,ret=m.group(1),m.group(3),m.group(4),m.group(5),m.group(6)
            if nm in ('<init>','<clinit>'): continue
            t=idx.get(tc)
            if not t: continue
            k=nm+'('+args+')'+ret
            if k not in t: continue
            priv,stat=t[k]
            if op in ('virtual','super') and priv:
                if tc==cls:
                    new=new.replace(m.group(0),m.group(0).replace('invoke-'+op,'invoke-direct',1),1); dire+=1
                else:
                    if set_public(paths[tc],k): pub+=1
            elif op=='direct' and not priv:
                new=new.replace(m.group(0),m.group(0).replace('invoke-direct','invoke-virtual',1),1); dire+=1
        if new!=orig: open(p,'w',encoding='utf-8').write(new)
    tot_pub+=pub; tot_dir+=dire
    print("第 %d 轮：改 public %d，改调用方式 %d"%(rnd+1,pub,dire))
    if pub==0 and dire==0: break
print("合计 public %d / 调用方式 %d"%(tot_pub,tot_dir))