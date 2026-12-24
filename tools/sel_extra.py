# -*- coding: utf-8 -*-
"""生成 donor 侧需要额外注入的 FloatHandleController 嵌套类清单。"""
import json

DON = "D:/灵动窗口_5200/scan/donor_oplus_services.jsonl"
C17 = "D:/灵动窗口_5200/scan/c17_oplus_services.jsonl"
BASE = "Lcom/android/server/wm/FloatHandleController$"


def load(p):
    return {json.loads(l)["c"] for l in open(p, encoding="utf-8")}


don = load(DON)
c17 = load(C17)
extra = sorted(c for c in don if c.startswith(BASE) and c not in c17)
open(r"D:\灵动窗口_5200\work\sel_extra.txt", "w", encoding="utf-8").write(",".join(extra))
print(len(extra), "classes")
for c in extra:
    print(" ", c)
