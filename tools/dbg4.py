# -*- coding: utf-8 -*-
import collections
exec(open(r"D:\灵动窗口_5200\tools\portmissing.py",encoding="utf-8").read().split("rounds=0")[0])
port=scan(PORT)
t='Lcom/android/server/wm/floathandle/FloatHandleViewManager;'
sup,ms,fl,p,L,mm,ff=port[t]
print("L 行数",len(L),"文件",p)
hits=[ln.strip() for ln in L if 'createView' in ln]
for h in hits: print("HIT:",h[:110], "-> match", bool(CALL.search(h)))
print("type of L:",type(L))