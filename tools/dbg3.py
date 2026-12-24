# -*- coding: utf-8 -*-
import re
exec(open(r"D:\灵动窗口_5200\tools\portmissing.py",encoding="utf-8").read().split("rounds=0")[0])
line="invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->createView()Lcom/android/server/wm/floathandle/FloatHandleView;"
m=CALL.search(line)
print("match:",m.groups() if m else None)
print("CALL pattern:",CALL.pattern)