# -*- coding: utf-8 -*-
def show(p,key,before=3,after=30):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if key in l:
            for k in range(max(0,i-before),min(len(L),i+after)):
                print("%d| %s"%(k+1,L[k].rstrip()))
            return
show(r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali",":cond_lively_panel",14,14)
print("\n########\n")
show(r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\PanoramaFoldAnimationExecutor.smali","cond_lively_skip",32,6)