# -*- coding: utf-8 -*-
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\floathandle\FloatHandleViewManager.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
def dump(key):
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            j=i
            out=[]
            while j<len(L):
                s=L[j].strip()
                out.append(s)
                if s=='.end method': break
                j+=1
            print("="*60); print(out[0])
            for s in out[1:]:
                if s and not s.startswith(('.line','.local','.end local','.param','.registers','.prologue')): print("  "+s)
            return
dump("stopAnimationsBeforeDisplayRotation")
dump("refreshFloatHandleViewAfterDisplayRotationTransitionIfNeeded")