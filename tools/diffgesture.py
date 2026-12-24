# -*- coding: utf-8 -*-
import difflib,os
files=["GestureExclusionHelper.smali","GestureExclusionHelper$1.smali","FloatHandleView.smali","DisplayContentExtImpl.smali","DisplayContentExtImpl$GestureStaticExtImpl.smali","OplusWindowManagerServiceEx.smali"]
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
    return None
def norm(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    return [l.strip() for l in L if l.strip() and not l.strip().startswith(('.line','.local','.end local','.param','.registers','.prologue','.source'))]
for f in files:
    a=find(D,f); b=find(P,f)
    if not a or not b:
        print("%-54s 官方%s / 移植%s"%(f,'有' if a else '无','有' if b else '无')); continue
    na,nb=norm(a),norm(b)
    d=list(difflib.unified_diff(na,nb,'donor','port',lineterm='',n=0))
    print("%-54s 官方%d行 / C17 %d行  差异%d行"%(f,len(na),len(nb),len(d)))