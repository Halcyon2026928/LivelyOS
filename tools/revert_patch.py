# -*- coding: utf-8 -*-
import os,re,pickle,json,shutil
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
BACKUP=r"D:\灵动窗口_5200\work\backup\splice_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def head(path):
    sup=None;ifs=[]
    with open(path,encoding='utf-8',errors='replace') as fh:
        for ln in fh:
            s=ln.strip()
            if s.startswith('.super '): sup=s.split()[1]
            elif s.startswith('.implements '): ifs.append(s.split()[1])
            elif s.startswith('.field') or s.startswith('.method'): break
    return sup,tuple(ifs)
def parse(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    methods={};fields={};cur=None;buf=[]
    for ln in L:
        s=ln.strip()
        if cur is not None:
            buf.append(ln)
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); methods[sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')]='\n'.join(buf); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip(); fields[nm+':'+typ]=s
    return methods,fields
# 1) 回滚被改动的类
rep=json.load(open(r"D:\灵动窗口_5200\work\splice_applied.json"))
n=0
for r in rep:
    if r['op']=='patch':
        bk=os.path.join(BACKUP,r['file']); 
        if os.path.exists(bk):
            shutil.copyfile(bk,os.path.join(C3,r['file'])); n+=1
print("已回滚 %d 个类"%n)