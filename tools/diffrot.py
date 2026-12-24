# -*- coding: utf-8 -*-
import re,difflib
D=r"D:\灵动窗口_5200\work\donor_a16_c3"
P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def block(path,key):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    out=None
    for i,ln in enumerate(L):
        s=ln.strip()
        if s.startswith('.method') and key in s.replace(' ',''):
            out=[]
            for j in range(i,len(L)):
                out.append(L[j].rstrip())
                if L[j].strip()=='.end method': break
            break
    return out
def code(bl):
    r=[]
    for l in bl or []:
        s=l.strip()
        if not s or s.startswith('.line') or s.startswith('.local') or s.startswith('.end local') or s.startswith('.param') or s.startswith('.registers') or s.startswith('.prologue'): continue
        r.append(s)
    return r
cases=[
 ("FloatHandleController","com\\android\\server\\wm\\FloatHandleController.smali","onDisplayRotationTransitionStarting()V"),
 ("FloatHandleController","com\\android\\server\\wm\\FloatHandleController.smali","onDisplayRotationTransitionFinished()V"),
 ("FloatHandleViewManager","com\\android\\server\\wm\\floathandle\\FloatHandleViewManager.smali","stopAnimationsBeforeDisplayRotation()V"),
 ("FloatHandleViewManager","com\\android\\server\\wm\\floathandle\\FloatHandleViewManager.smali","refreshFloatHandleViewAfterDisplayRotationTransitionIfNeeded()V"),
]
for name,rel,key in cases:
    a=code(block(D+"\\"+rel,key)); b=code(block(P+"\\"+rel,key))
    print("="*70)
    print("%s.%s  官方 %d 行 / C17 %d 行"%(name,key,len(a),len(b)))
    if a==b: print("  内容一致"); continue
    d=list(difflib.unified_diff(a,b,'donor','port',lineterm='',n=1))
    for l in d[:60]: print("  "+l)