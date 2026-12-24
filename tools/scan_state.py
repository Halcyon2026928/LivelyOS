# -*- coding: utf-8 -*-
import re
p=r"E:\工作\gt8p\cap4_state.log"
blocks=[]
cur=None
for ln in open(p,encoding="utf-8",errors="replace"):
    s=ln.rstrip("\n")
    m=re.match(r"^== (\d\d:\d\d:\d\d)",s)
    if m:
        if cur: blocks.append(cur)
        cur={"t":m.group(1),"f":None,"tg":None,"sh":None,"vis":None}
        continue
    if cur is None: continue
    if "mCurrentFocus=" in s: cur["f"]=s.split("mCurrentFocus=")[1].strip()
    elif "mImeInputTarget=" in s: cur["tg"]=s.split("mImeInputTarget=")[1].strip()
    elif "mInputShown=" in s: cur["sh"]=s.split("mInputShown=")[1].strip()
    elif "mImeWindowVis=" in s: cur["vis"]=s.split("mImeWindowVis=")[1].strip()
if cur: blocks.append(cur)
def pk(w):
    if not w: return "-"
    m=re.search(r"u0 ([^/\s]+)/",w)
    return m.group(1) if m else ("IME" if "InputMethod" in w else w[:20])
prev=None
for b in blocks:
    k=(pk(b["f"]),pk(b["tg"]),b["sh"],b["vis"])
    if k!=prev:
        print(b["t"],"focus=%s"%pk(b["f"]),"target=%s"%pk(b["tg"]),"shown=%s"%b["sh"],"vis=%s"%b["vis"])
        prev=k