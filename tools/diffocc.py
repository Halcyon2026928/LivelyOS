# -*- coding: utf-8 -*-
import difflib
def methods(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out={}; i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip(); j=i; body=[]
            while j<len(L):
                body.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            out[sig]=body; i=j+1
        else: i+=1
    return out
def code(b): return [l for l in b if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FloatHandleController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
d=methods(D); p=methods(P)
k=".method public onConfigurationChange(Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V"
a=code(d[k]); b=code(p.get(k,[]))
print("官方 %d 行 / C17 %d 行"%(len(a),len(b)))
print("---- 官方全文 ----")
for l in a: print("  "+l)
if a!=b:
    print("---- 差异 ----")
    for l in difflib.unified_diff(a,b,'donor','port',lineterm='',n=1): print("  "+l)