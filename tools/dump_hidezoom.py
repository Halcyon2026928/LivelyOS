# -*- coding: utf-8 -*-
import os
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
def dump(sig,maxl=80):
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig in l:
            print("---- %s (%d 行起)"%(l.strip()[:110],i+1))
            j=i; n=0
            while j<len(L) and L[j].strip()!='.end method':
                t=L[j].strip()
                if t.startswith(('const-string','invoke-','if-','goto',':cond')) and n<maxl:
                    print("   %d| %s"%(j+1,t[:120])); n+=1
                j+=1
            print("   总行 %d"%(j-i+1)); return
dump('.method public hideZoomWindow(I)V')
dump('.method public onSwipeUPStart()V',200)