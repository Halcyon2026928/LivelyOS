# -*- coding: utf-8 -*-
import re, os
def methods(p):
    out = {}
    cur = None
    buf = []
    for ln in open(p, encoding="utf-8", errors="replace").read().split("\n"):
        s = ln.strip()
        m = re.match(r"^\.method\s+(.*)$", s)
        if m:
            cur = m.group(1).strip(); buf = []; continue
        if cur is not None:
            if s == ".end method":
                out[cur] = "\n".join(buf); cur = None; continue
            if s.startswith(".line") or s == "":
                continue
            buf.append(s)
    return out

NAME = "FlexibleTaskController$TouchListener.smali"
A = os.path.join(r"D:\灵动窗口_5200\work\official5200_c3\smali\com\android\server\wm", NAME)
B = os.path.join(r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm", NAME)
print("exist", os.path.exists(A), os.path.exists(B))
if os.path.exists(A) and os.path.exists(B):
    ma, mb = methods(A), methods(B)
    for k in sorted(set(ma) | set(mb)):
        if ma.get(k) == mb.get(k): st = "SAME"
        elif k in ma and k in mb: st = "DIFF"
        elif k in mb: st = "ADDED"
        else: st = "REMOVED"
        print(st, "|", k)