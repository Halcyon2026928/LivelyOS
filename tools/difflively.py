# -*- coding: utf-8 -*-
import difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def block(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,ln in enumerate(L):
        if ln.strip().startswith('.method'):
            sig=ln.strip().replace(' ','')
            if key in sig:
                out=[]
                for j in range(i,len(L)):
                    out.append(L[j].strip())
                    if L[j].strip()=='.end method': break
                return out
    return None
def code(bl):
    return [l for l in (bl or []) if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue','.annotation','.end annotation','.source'))]
cases=[
 ("FloatHandleController","com\\android\\server\\wm\\FloatHandleController.smali","isLively(I)Z"),
 ("FloatHandleController","com\\android\\server\\wm\\FloatHandleController.smali","getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;"),
 ("FlexibleTaskController","com\\android\\server\\wm\\FlexibleTaskController.smali","getOplusFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/OplusFlexibleInfoManager;"),
]
for name,rel,key in cases:
    a=code(block(D+"\\"+rel,key)); b=code(block(P+"\\"+rel,key))
    print("="*66)
    print("%s.%s 官方 %d 行 / C17 %d 行"%(name,key[:40],len(a),len(b)))
    if a==b: print("  一致"); continue
    for l in list(difflib.unified_diff(a,b,'donor','port',lineterm='',n=1))[:45]: print("  "+l)