# -*- coding: utf-8 -*-
import difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
def block(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,ln in enumerate(L):
        if ln.strip().startswith('.method') and key in ln.replace(' ',''):
            out=[]
            for j in range(i,len(L)):
                out.append(L[j].strip())
                if L[j].strip()=='.end method': break
            return out
    return None
def code(bl):
    return [l for l in (bl or []) if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue','.annotation','.end annotation','.source'))]
k='addBottomIntersectZoneAndShowIfNeed'
a=block(D,k); b=block(P,k)
print("官方 %d 行 / C17 %d 行"%(len(a or []),len(b or [])))
print("---- 官方 ----")
for l in code(a): print("  "+l)
print("---- C17 ----")
for l in code(b): print("  "+l)
print("---- 差异 ----")
for l in list(difflib.unified_diff(code(a),code(b),'donor','port',lineterm='',n=1))[:40]: print("  "+l)