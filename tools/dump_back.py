# -*- coding: utf-8 -*-
import os
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm"
def dump(f,sig):
    p=os.path.join(P,f)
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig in l:
            print("==== %s :: %s (%d 起)"%(f,l.strip()[:110],i+1))
            j=i
            while j<len(L) and L[j].strip()!='.end method':
                t=L[j].strip()
                if t.startswith(('invoke-','const-string','if-',':cond',':goto','goto','return','sget','iget','new-instance','iput')):
                    print("  %d| %s"%(j+1,t[:120]))
                j+=1
            print("  --- 共 %d 行"%(j-i+1)); return
dump("PanoramaState.smali","onBackPressed()V")
dump("PanoramaState.smali","onBackKey()V")
dump("PanoramaFoldMultiFlexibleAppState.smali","onBackKey()V")