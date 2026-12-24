# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
def find(name):
    for dp,dn,fn in os.walk(D):
        if name in fn: return os.path.join(dp,name)
def dump(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            print("="*60); print(out[0])
            for s in out[1:]:
                if s and not s.startswith(('.line','.local','.end local','.param','.registers','.prologue')): print("  "+s)
            return
dump(find('FloatHandleView.smali'),'setSystemGestureExclusion')
print("\n==== 官方还有谁设置系统手势排除 ====")
for dp,dn,fn in os.walk(D):
    for f in fn:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        L=open(p,encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if ('setSystemGestureExclusion' in s or 'SystemGestureExclusionRects' in s) and f!='FloatHandleView.smali':
                print("  %-50s %-5d %-70s ← %s"%(f,i+1,s[:70],cur[7:80]))