# -*- coding: utf-8 -*-
def enc(p,ln):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    for i in range(ln-1,-1,-1):
        if L[i].strip().startswith('.method'): return L[i].strip()[7:120]
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali"
print("移植 调用点所属方法:")
for ln in (48664,49531,156431): print("  %d -> %s"%(ln,enc(P,ln)))
print("官方 调用点所属方法:")
for ln in (37658,38362): print("  %d -> %s"%(ln,enc(D,ln)))