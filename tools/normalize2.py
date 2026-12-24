# -*- coding: utf-8 -*-
import os,re
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
CALL=re.compile(r'invoke-(virtual|super|direct|static)(/range)?\s+\{([^}]*)\},\s*(L[\w/$]+;)->([\w$<>]+)\(([^)]*)\)(\S+)')
def build():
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
    return idx
def set_public(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n'); ch=False
    for i,ln in enumerate(L):
        s=ln.strip()
        if not s.startswith('.method'): continue
        sig=s[7:].strip(); j=sig.find('('); k=sig[sig.rfind(' ',0,j)+1:].replace(' ','')
        if k!=key: continue
        head,rest=sig.split('(',1); parts=head.split()
        if 'private' not in parts: continue
        parts=[x for x in parts if x!='private']+['public']
        L[i]='.method '+' '.join(parts)+'('+rest; ch=True; break
    if ch: open(path,'w',encoding='utf-8').write('\n'.join(L))
    return ch
def drop_first(inner,rng):
    if rng:
        t=[x.strip() for x in inner.split('..')]
        return t[1]+' .. '+t[1] if len(t)==2 else inner
    parts=[x.strip() for x in inner.split(',')]
    return ', '.join(parts[1:])
tot={'pub':0,'call':0,'static':0}
for rnd in range(8):
    idx=build(); pub=call=stat=0
    for cls,(ms,p) in list(idx.items()):
        orig=open(p,encoding='utf-8',errors='replace').read(); new=orig
        for m in CALL.finditer(orig):
            op,rng,inner,tc,nm,args,ret=m.group(1),m.group(2),m.group(3),m.group(4),m.group(5),m.group(6),m.group(7)
            if nm in ('<init>','<clinit>'): continue
            t=idx.get(tc)
            if not t: continue
            k=nm+'('+args+')'+ret
            if k not in t[0]: continue
            priv,isstat=t[0][k]
            line=m.group(0)
            if op in ('virtual','super') and priv:
                if tc==cls:
                    new=new.replace(line,line.replace('invoke-'+op,'invoke-direct',1),1); call+=1
                else:
                    if set_public(t[1],k): pub+=1
            elif op=='direct' and not priv:
                new=new.replace(line,line.replace('invoke-direct','invoke-virtual',1),1); call+=1
            elif (op=='static')!=isstat:
                if op!='static':  # 实例调用打到静态方法 -> 去掉首寄存器
                    nl='invoke-static'+('/range' if rng else '')+' {'+drop_first(inner,bool(rng))+'}, '+tc+'->'+nm+'('+args+')'+ret
                else:            # 静态调用打到实例方法 -> 无接收者，只能改回原实例调用
                    nl='invoke-virtual'+('/range' if rng else '')+' {'+inner+'}, '+tc+'->'+nm+'('+args+')'+ret
                new=new.replace(line,nl,1); stat+=1
        if new!=orig: open(p,'w',encoding='utf-8').write(new)
    tot['pub']+=pub; tot['call']+=call; tot['static']+=stat
    print("第 %d 轮 public=%d 调用方式=%d 静态=%d"%(rnd+1,pub,call,stat))
    if pub==0 and call==0 and stat==0: break
print("合计 %s"%tot)