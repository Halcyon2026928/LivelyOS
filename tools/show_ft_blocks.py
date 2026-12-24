# -*- coding: utf-8 -*-
D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskTransitionController.smali"
L=open(D,encoding='utf-8',errors='replace').read().split('\n')
for a,b in ((8560,8660),(9606,9700)):
    print("\n########## %d-%d ##########"%(a,b))
    for k in range(a-1,b):
        t=L[k].strip()
        if t and not t.startswith(('.line','.local','.end local','.restart','.param','.prologue')):
            print("%d| %s"%(k+1,t[:110]))