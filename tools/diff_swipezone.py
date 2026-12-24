# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and key in l:
            out=[]; j=i
            while j<len(L):
                s=L[j].strip(); out.append(s)
                if s=='.end method': break
                j+=1
            return out
def code(b): return [l for l in (b or []) if l and not l.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
for key in ('isTouchInNavigateSwipeZone(Lcom/android/server/wm/DisplayContent;II)Z','isTouchInNavigateSwipeZone(II)Z'):
    a=meth(find(D,'OplusZoomDisplay.smali'),key); b=meth(find(P,'OplusZoomDisplay.smali'),key)
    print("="*60); print(key,"官方",len(code(a)),"C17",len(code(b)))
    for l in code(a)[:40]: print("  "+l)
    if a and b and code(a)!=code(b):
        print("  ---- 差异 ----")
        for l in difflib.unified_diff(code(a),code(b),'donor','port',lineterm='',n=1): print("  "+l)
print("\n==== 谁调用 isTouchInNavigateSwipeZone（官方）====")
for dp,dn,fn in os.walk(D):
    for f in fn:
        if not f.endswith('.smali'): continue
        L=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read().split('\n')
        cur=''
        for i,l in enumerate(L):
            s=l.strip()
            if s.startswith('.method'): cur=s
            if 'isTouchInNavigateSwipeZone' in s and 'invoke' in s:
                print("  %-44s %-5d ← %s"%(f,i+1,cur[7:90]))