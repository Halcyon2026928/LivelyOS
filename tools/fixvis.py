# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
def parse(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    out=[];cur=None;buf=[]
    for ln in L:
        s=ln.strip()
        if cur is not None:
            buf.append(ln)
            if s=='.end method':
                sig=buf[0].strip()[7:].strip()
                k=sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')
                out.append((k,'\n'.join(buf))); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln]
    return out
open_to_public=0;finalc=0
for r in rep:
    p=os.path.join(C3,r['file']); cls=r['cls']
    ms=parse(p)
    # 现有代码（全部方法体，含回填的）里的 virtual/super 调用目标
    vcall=set(re.findall(r'invoke-(?:virtual|super)[^\n]*?'+re.escape(cls)+r'->([\w$<>]+)\(',open(p,encoding='utf-8',errors='replace').read()))
    txt=open(p,encoding='utf-8',errors='replace').read(); new=txt; ch=False
    for k,body in ms:
        if k.split('(')[0] in vcall:
            first=body.split('\n',1)[0]
            if re.match(r'^\.method\s+(?:.*\s)?private\s',first):
                fixed=re.sub(r'(^\.method\s+)((?:.*?\s)?)private\s',r'\1\2public ',first,count=1)
                new=new.replace(body,fixed+body[len(first):],1); ch=True; open_to_public+=1
    if ch: open(p,'w',encoding='utf-8').write(new)
print("改为 public 的回填方法 %d 个"%open_to_public)