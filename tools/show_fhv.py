# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
for dp,dn,fn in os.walk(D):
    if 'FloatHandleView.smali' in fn:
        p=os.path.join(dp,'FloatHandleView.smali')
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if 'GestureExclusion' in s:
                print("%-72s ← %s"%(s[:72],cur[7:90]))
        print("\n---- 所在方法附近 40 行 ----")
        for i,l in enumerate(L):
            if 'GestureExclusion' in l:
                for k in range(max(0,i-12),min(len(L),i+14)):
                    print("%-6d %s"%(k+1,L[k].strip()[:110]))
                break
        break