# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
def head(p):
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if s.startswith('.super '): return s.split()[1]
        if s.startswith('.field') or s.startswith('.method'): break
    return None
def key2full(sig):
    i=sig.find('('); return sig[sig.rfind(' ',0,i)+1:].replace(' ','')
conf=0;drop=0
for r in rep:
    p=os.path.join(C3,r['file'])
    sup=head(p)
    if not sup: continue
    sp=os.path.join(C3,sup[1:-1]+'.smali')
    if not os.path.exists(sp): continue
    stxt=open(sp,encoding='utf-8',errors='replace').read()
    sm={}
    for m in re.finditer(r'(?m)^\.method\s+([^\n]*)',stxt):
        k=key2full(m.group(1).strip()); sm.setdefault(k.split('(')[0]+'('+k.split('(')[1].split(')')[0]+')',set()).add(k)
    txt=open(p,encoding='utf-8',errors='replace').read()
    new=txt; changed=False
    for m in re.finditer(r'(?ms)^\.method\s+([^\n]*)\n.*?^\.end method\n?',txt):
        k=key2full(m.group(1).strip())
        base=k.split('(')[0]+'('+k.split('(')[1].split(')')[0]+')'
        if base in sm and k not in sm[base]:
            conf+=1
            new=new.replace(m.group(0),'',1); changed=True; drop+=1
    if changed:
        open(p,'w',encoding='utf-8').write(new)
print("父类同名不同返回值冲突 %d 处，已删除 %d 个方法"%(conf,drop))