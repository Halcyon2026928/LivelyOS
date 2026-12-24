# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\BackNavigationControllerExtImpl.smali"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\BackNavigationControllerExtImpl.smali"
def methods(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    out={}; i=0
    while i<len(L):
        if L[i].strip().startswith('.method'):
            sig=L[i].strip()[7:]; j=i; buf=[]
            while j<len(L):
                buf.append(L[j]); 
                if L[j].strip()=='.end method': break
                j+=1
            out[sig]=buf; i=j+1
        else: i+=1
    return out
A=methods(D); B=methods(P)
print("官方方法 %d / 移植 %d"%(len(A),len(B)))
print("\n== 官方有、移植没有 ==")
for s in A:
    if s not in B: print("  - %s (%d行)"%(s[:110],len(A[s])))
print("\n== 移植有、官方没有（A17 新增入口候选）==")
for s in B:
    if s not in A: print("  + %s (%d行)"%(s[:110],len(B[s])))
print("\n== 同名但行数差 >5 ==")
for s in A:
    if s in B and abs(len(A[s])-len(B[s]))>5:
        print("  ~ %s  官方%d / 移植%d"%(s[:110],len(A[s]),len(B[s])))