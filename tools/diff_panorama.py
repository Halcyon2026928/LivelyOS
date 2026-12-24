# -*- coding: utf-8 -*-
import os,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def meth(path,sig):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out=[]
    for i,l in enumerate(L):
        if l.strip().startswith('.method') and sig in l:
            j=i; buf=[]
            while j<len(L):
                buf.append(L[j].strip())
                if L[j].strip()=='.end method': break
                j+=1
            out.append(buf)
    return out
def code(b): return [x for x in b if x and not x.startswith(('.line','.local','.end local','.param','.registers','.prologue'))]
for f,sig in [("OplusPanoramaWorkBranchController.smali","hideZoomWindow(I)V"),
              ("PanoramaFoldWorkBranchController.smali","hideZoomWindow(I)V"),
              ("PanoramaFoldWorkBranchController.smali","startToMiniWhenMultiFlexible"),
              ("PanoramaFoldWorkBranchController.smali","switchStateAllToOther")]:
    a=meth(find(D,f),sig); b=meth(find(P,f),sig)
    print("="*70); print("%s  %s   官方%d个/%d行  C17 %d个/%d行"%(f,sig,len(a),len(code(a[0])) if a else 0,len(b),len(code(b[0])) if b else 0))
    if a and b:
        ca,cb=code(a[0]),code(b[0])
        if ca==cb: print("  逐行一致")
        else:
            d=list(difflib.unified_diff(ca,cb,'donor','port',lineterm='',n=1))
            print("  差异 %d 行"%len(d))
            for l in d[:60]: print("  "+l)