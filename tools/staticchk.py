# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
BK=r"D:\灵动窗口_5200\work\backup\splice2_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
def methods(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    out=[];cur=None;buf=[]
    for ln in L:
        s=ln.strip()
        if cur is not None:
            buf.append(ln)
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); k=sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')
                out.append((k,'\n'.join(buf))); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln]
    return out
removed=0; names=[]
for r in rep:
    cls=r['cls']; cur=os.path.join(C3,r['file']); bk=os.path.join(BK,r['file'])
    if not os.path.exists(bk): continue
    btxt=open(bk,encoding='utf-8',errors='replace').read()
    # 现有代码里对自身的调用方式
    calls={}
    for m in re.finditer(r'invoke-(static|virtual|super|direct|interface)[^\n]*?'+re.escape(cls)+r'->([\w$<>]+)\(',btxt):
        calls.setdefault(m.group(2),set()).add(m.group(1))
    bkeys=set(k for k,_ in methods(bk))
    txt=open(cur,encoding='utf-8',errors='replace').read(); new=txt; ch=False
    for k,body in methods(cur):
        if k in bkeys: continue                      # 原有方法，不动
        nm=k.split('(')[0]; decl=body.split('\n',1)[0]
        is_static=bool(re.search(r'\bstatic\b',decl))
        kinds=calls.get(nm)
        if not kinds: continue
        bad=False
        if is_static and (kinds & {'virtual','super','direct','interface'}): bad=True
        if (not is_static) and ('static' in kinds) and not (kinds-{'static'}): bad=True
        if bad:
            new=new.replace(body+'\n','',1) or new.replace(body,'',1)
            removed+=1; names.append((cls.split('/')[-1],nm,is_static,sorted(kinds)))
    if ch or new!=txt: open(cur,'w',encoding='utf-8').write(new)
print("静态/实例调用方式不一致，移除 %d 个回填方法"%removed)
for n in names[:15]: print("  ",n)