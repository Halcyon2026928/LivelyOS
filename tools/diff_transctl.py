# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskTransitionController.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskTransitionController.smali"
def methods(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    out={}
    i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip()[7:]
            j=i; buf=[]
            while j<len(L):
                buf.append(L[j].rstrip())
                if L[j].strip()=='.end method': break
                j+=1
            out.setdefault(sig,[]).append(buf); i=j+1
        else: i+=1
    return out
A=methods(D); B=methods(P)
print("官方方法数 %d / 移植 %d"%(len(A),len(B)))
print("\n== 官方含 isLively 的方法，在移植侧的情况 ==")
for sig,bufs in A.items():
    body='\n'.join(bufs[0])
    if 'isLively' not in body: continue
    print("\n--- %s   官方 %d 行, isLively x%d"%(sig[:120],len(bufs[0]),body.count('isLively')))
    if sig in B:
        pb='\n'.join(B[sig][0])
        print("    移植: %d 行, isLively x%d"%(len(B[sig][0]),pb.count('isLively')))
    else:
        print("    移植: 该方法缺失")