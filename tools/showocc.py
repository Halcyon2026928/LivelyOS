# -*- coding: utf-8 -*-
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method public onConfigurationChange'):
        j=i; out=[]
        while j<len(L):
            out.append((j+1,L[j]))
            if L[j].strip()=='.end method': break
            j+=1
        print("方法行范围: %d - %d"%(out[0][0],out[-1][0]))
        for n,s in out[:36]:
            print("%6d| %s"%(n,s))
        break