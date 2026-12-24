# -*- coding: utf-8 -*-
import difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
KEY='relayoutFlexibleTaskWhenDisplayChanged(Lcom/android/server/wm/Task;Landroid/util/ArrayMap;Landroid/view/SurfaceControl$Transaction;FLandroid/os/Bundle;)V'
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
a=block(D,KEY); b=block(P,KEY)
print("官方 %d 行 / C17 %d 行"%(len(code(a)),len(code(b))))
d=list(difflib.unified_diff(code(a),code(b),'donor','port',lineterm='',n=2))
print("差异块 %d 行"%len(d))
for l in d[:120]: print("  "+l)