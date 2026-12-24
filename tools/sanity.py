# -*- coding: utf-8 -*-
import os,re,json
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
rep=json.load(open(r"D:\灵动窗口_5200\work\splice2_applied.json"))
ab=0;sup=0;empty=0
for r in rep:
    p=os.path.join(C3,r['file'])
    txt=open(p,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'(?m)^\.method\s+([^\n]*)\n(.*?)^\.end method',txt,re.S):
        decl,body=m.group(1),m.group(2)
        if ' abstract ' in ' '+decl+' ' or decl.strip().startswith('abstract'): ab+=1
        if 'invoke-super' in body: sup+=1
        if not re.search(r'(?m)^\s{4}\S',body): empty+=1
print("abstract 声明 %d / 含 invoke-super 的方法 %d / 空体方法 %d"%(ab,sup,empty))