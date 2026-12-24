# -*- coding: utf-8 -*-
import difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def block(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,ln in enumerate(L):
        if ln.strip().startswith('.method'):
            if key in ln.strip().replace(' ',''):
                out=[]
                for j in range(i,len(L)):
                    out.append(L[j].strip())
                    if L[j].strip()=='.end method': break
                return out
    return None
def code(bl):
    return [l for l in (bl or []) if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
rel="com\\android\\server\\wm\\OplusZoomSettingsObserver.smali"
for key in ["isLivelySupportAndEnable()Z","isLivelySupport()Z"]:
    a=code(block(D+"\\"+rel,key)); b=code(block(P+"\\"+rel,key))
    print("="*60); print("%s 官方 %d 行 / C17 %d 行"%(key,len(a),len(b)))
    print("---- 官方 ----")
    for l in a: print("  "+l)
    if a!=b:
        print("---- 差异 ----")
        for l in list(difflib.unified_diff(a,b,'donor','port',lineterm='',n=1))[:30]: print("  "+l)