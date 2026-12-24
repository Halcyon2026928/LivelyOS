# -*- coding: utf-8 -*-
"""搬运 donor FloatHandleController$5（lively→默认态动画回调）并补 -$$Nest$fgetmFlexibleTaskController bridge。"""
import io, os, shutil, re
D = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
HOST = os.path.join(D, "FloatHandleController.smali")
DONOR = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FloatHandleController.smali"
DONOR5 = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FloatHandleController$5.smali"
DST5 = os.path.join(D, "FloatHandleController$5.smali")

# 1) 复制 $5（类名保持不变，引用已指向 $5）
shutil.copy2(DONOR5, DST5)
print("copied $5:", os.path.getsize(DST5))

# 2) 补 host bridge
nd = io.open(DONOR, encoding="utf-8").read().split("\n")
body = None
for i, ln in enumerate(nd):
    if ln.startswith(".method static bridge synthetic -$$Nest$fgetmFlexibleTaskController"):
        j = i + 1
        while not nd[j].startswith(".end method"):
            j += 1
        body = nd[i:j+1]
        break
assert body, "donor bridge not found"

hl = io.open(HOST, encoding="utf-8").read().rstrip("\n").split("\n")
if any("-$$Nest$fgetmFlexibleTaskController(" in x for x in hl):
    print("bridge already present")
else:
    hl.append("")
    hl.extend(body)
    io.open(HOST, "w", encoding="utf-8", newline="\n").write("\n".join(hl) + "\n")
    print("bridge appended:", len(body), "lines")
