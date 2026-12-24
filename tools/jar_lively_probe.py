# -*- coding: utf-8 -*-
"""在指定扫描清单中按关键词统计命中类/方法（用于确认某 jar 是否含 Lively 代码）。"""
import json
import re
import sys

PATH = sys.argv[1]
PAT = re.compile(sys.argv[2] if len(sys.argv) > 2 else r"(Lively|floathandle|FloatHandle|LivelyFloat|FlexibleLively)")

cls_hit, mem_hit = [], []
for line in open(PATH, encoding="utf-8"):
    d = json.loads(line)
    c = d["c"]
    if PAT.search(c):
        cls_hit.append(c)
        continue
    for m in d.get("m", []):
        if PAT.search(m):
            mem_hit.append((c, m))
    for f in d.get("f", []):
        if PAT.search(f):
            mem_hit.append((c, "FIELD " + f))

print("file:", PATH)
print("class hit:", len(cls_hit))
for c in cls_hit[:60]:
    print("  C", c)
print("member hit in non-hit classes:", len(mem_hit))
for c, m in mem_hit[:80]:
    print("  M", c, m)
