# -*- coding: utf-8 -*-
import os,pickle,json,shutil
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
BACKUP=r"D:\灵动窗口_5200\work\backup\splice_20261214"
CLS=__import__('re').compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
plan=pickle.load(open(r"D:\灵动窗口_5200\work\splice_final.pkl","rb"))
copy=plan["copy"]; patch=plan["plan"]
def methods_of(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    m={};f={};cur=None;buf=[]
    for ln in L:
        s=ln.strip()
        if cur is not None:
            buf.append(ln)
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); m[sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')]='\n'.join(buf); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip(); f[nm+':'+typ]=s
    return m,f
rep=[];newl=0
for c in copy:
    rel=os.path.relpath(os.path.join(DONOR,c[1:-1]+'.smali'),DONOR)
    dst=os.path.join(C3,rel); os.makedirs(os.path.dirname(dst),exist_ok=True)
    t=open(os.path.join(DONOR,rel),encoding='utf-8',errors='replace').read()
    open(dst,'w',encoding='utf-8').write(t)
    rep.append({"op":"new","cls":c,"file":rel,"lines":t.count('\n')+1}); newl+=t.count('\n')+1
for c,ms in patch.items():
    rel=c[1:-1]+'.smali'; src=os.path.join(C3,rel)
    if not os.path.exists(src): rep.append({"op":"skip","cls":c}); continue
    old=open(src,encoding='utf-8',errors='replace').read()
    bk=os.path.join(BACKUP,rel); os.makedirs(os.path.dirname(bk),exist_ok=True)
    if not os.path.exists(bk): open(bk,'w',encoding='utf-8').write(old)
    dm,df=methods_of(os.path.join(DONOR,rel))
    pm,pf=methods_of(src)
    addf=[v for k,v in df.items() if k not in pf]
    add=''.join(x.rstrip('\n')+'\n' for x in addf)
    add+=''.join(dm[k].rstrip('\n')+'\n' for k in ms)
    new=old if old.endswith('\n') else old+'\n'
    new=new+'\n'+add
    open(src,'w',encoding='utf-8').write(new)
    d=len(new.split('\n'))-len(old.split('\n')); newl+=d
    rep.append({"op":"patch","cls":c,"file":rel,"methods":len(ms),"fields":len(addf),"delta":d})
json.dump(rep,open(r"D:\灵动窗口_5200\work\splice_applied.json","w"),ensure_ascii=False,indent=1)
print("新增类 %d / 回填类 %d / 总新增行 %d"%(len(copy),len(patch),newl))
print("备份:",BACKUP)