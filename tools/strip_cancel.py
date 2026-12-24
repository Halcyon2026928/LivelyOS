# -*- coding: utf-8 -*-
import os,re
f=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleWindowAnimator$3.smali"
L=open(f,encoding='utf-8').read().split('\n')
targets=['onAnimationCancel(Landroid/animation/Animator;)V','$r8$lambda$fiPG1wMZ1jt7PEmKAYgv3wHv0DU(']
out=[];i=0;removed=[]
while i<len(L):
    s=L[i].strip()
    if s.startswith('.method') and any(t in s.replace(' ','') or t in s for t in targets):
        j=i
        while j<len(L) and L[j].strip()!='.end method': j+=1
        removed.append((s, j-i+1)); i=j+1; continue
    out.append(L[i]); i+=1
open(f,'w',encoding='utf-8').write('\n'.join(out))
for r in removed: print("删除方法：%s  行数 %d"%r)
print("总删除行 %d"%sum(r[1] for r in removed))
lam=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleWindowAnimator$3$$ExternalSyntheticLambda2.smali"
if os.path.exists(lam):
    n=len(open(lam,encoding='utf-8').read().split('\n'))
    os.remove(lam); print("删除文件 Lambda2，行数 %d"%n)