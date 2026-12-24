# -*- coding: utf-8 -*-
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskTransitionController.smali"
L=open(D,encoding='utf-8',errors='replace').read().split('\n')
# 定位 finishTransition
s=None
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'public finishTransition(Landroid/util/ArraySet;Lcom/android/server/wm/Transition;)V' in l:
        s=i; break
e=s
while L[e].strip()!='.end method': e+=1
print("finishTransition 范围 %d-%d"%(s+1,e+1))
hits=[i for i in range(s,e) if 'isLively' in L[i]]
for h in hits:
    print("\n########## isLively 行 %d ##########"%(h+1))
    for k in range(max(s,h-18),min(e,h+18)):
        print("%d| %s"%(k+1,L[k]))