# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,sig_prefix):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig_prefix in l:
            out=[]; j=i
            while j<len(L):
                out.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            return out
    return None
for f in ["FlexibleWindowManagerService.smali","DisplayPolicyExtImpl.smali"]:
    a=meth(find(D,f),'handleSwipeUpFromBottom'); b=meth(find(P,f),'handleSwipeUpFromBottom')
    print("="*70); print(f,"handleSwipeUpFromBottom  官方",len(a or []),"行 / C17",len(b or []),"行")
    if not a: print("  官方无此方法"); continue
    if not b: print("  C17 缺失"); continue
    ca=[x for x in a if x and not x.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
    cb=[x for x in b if x and not x.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
    if ca==cb: print("  逐行一致"); continue
    for l in difflib.unified_diff(ca,cb,'donor','port',lineterm='',n=2): print("  "+l)