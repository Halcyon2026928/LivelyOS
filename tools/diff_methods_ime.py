# -*- coding: utf-8 -*-
import re,os,sys,io
A=r"D:\灵动窗口_5200\work\official5200_c3\smali\com\android\server\wm"
B=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm"
def methods(p):
    txt=open(p,encoding="utf-8",errors="replace").read()
    lines=txt.split("\n")
    out={}
    cur=None;buf=[]
    for ln in lines:
        m=re.match(r"^\.method\s+(.*)$",ln)
        if m:
            cur=m.group(1).strip();buf=[ln];continue
        if cur is not None:
            buf.append(ln)
            if ln.strip()==".end method":
                out[cur]="\n".join(buf);cur=None;buf=[]
    return out
for name in ["WindowStateExtImpl.smali","FlexibleTaskController.smali","FloatHandleController.smali","DisplayContentExtImpl.smali"]:
    pa=os.path.join(A,name);pb=os.path.join(B,name)
    if not (os.path.exists(pa) and os.path.exists(pb)):
        print("MISSING",name,os.path.exists(pa),os.path.exists(pb));continue
    ma=methods(pa);mb=methods(pb)
    same=[k for k in mb if k in ma and ma[k]==mb[k]]
    diff=[k for k in mb if k in ma and ma[k]!=mb[k]]
    added=[k for k in mb if k not in ma]
    removed=[k for k in ma if k not in mb]
    print("="*20,name)
    print(" same=%d diff=%d added=%d removed=%d"%(len(same),len(diff),len(added),len(removed)))
    print(" ADDED:");[print("   +",k) for k in added]
    print(" DIFF:");[print("   ~",k) for k in diff]
    print(" REMOVED:");[print("   -",k) for k in removed]
