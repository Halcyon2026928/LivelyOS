# -*- coding: utf-8 -*-
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\PanoramaFoldAnimationExecutor.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
def dump(sig,start_kw=None):
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig in l:
            print("---- %s  (%d 起)"%(l.strip()[:110],i+1))
            j=i
            while j<len(L) and L[j].strip()!='.end method':
                print("%d| %s"%(j+1,L[j])); j+=1
            print("--- 共 %d 行"%(j-i+1)); return
dump('shouldSkipEarlyTaskChangeInfo')