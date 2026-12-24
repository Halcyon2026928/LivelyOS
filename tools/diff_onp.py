# -*- coding: utf-8 -*-
import re, os, difflib
def methods(p):
    out={}; cur=None; buf=[]
    for ln in open(p, encoding="utf-8", errors="replace").read().split("\n"):
        s=ln.strip()
        m=re.match(r"^\.method\s+(.*)$", s)
        if m:
            cur=m.group(1).strip(); buf=[]; continue
        if cur is not None:
            if s==".end method":
                out[cur]="\n".join(buf); cur=None; continue
            if s.startswith(".line") or s=="" or s.startswith(".local") or s.startswith(".end local") or s.startswith(".restart local") or s.startswith(".param"): continue
            buf.append(s)
    return out
NAME="FlexibleTaskController$TouchListener.smali"
A=os.path.join(r"D:\灵动窗口_5200\work\official5200_c3\smali\com\android\server\wm", NAME)
B=os.path.join(r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm", NAME)
ma, mb = methods(A), methods(B)
k=[x for x in mb if "onPointerEvent" in x][0]
d=list(difflib.unified_diff(ma.get(k,"").split("\n"), mb[k].split("\n"), "stockC17", "port", lineterm="", n=2))
print("\n".join(d))