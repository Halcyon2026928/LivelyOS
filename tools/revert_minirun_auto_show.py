# -*- coding: utf-8 -*-
"""删除 exeAddFloatView 尾部注入的“收球即展开面板”逻辑，恢复 C17 原版收球。"""
import io
P = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali"
lines = io.open(P, encoding="utf-8").read().split("\n")
start = None
for i, ln in enumerate(lines):
    if "# flexwin: 后台运行(needRun, info.type==1) 收球后立即展开" in ln:
        start = i
        break
assert start is not None, "注入块未找到"
end = None
for j in range(start, start + 40):
    if lines[j].strip() == ":cond_flexwin_no_lively":
        end = j
        break
assert end is not None, "注入块尾未找到"
removed = end - start + 1
# 删掉块，并清掉块前可能留的空行
del lines[start:end + 1]
if start - 1 >= 0 and lines[start - 1].strip() == "" and lines[start].strip() == "":
    del lines[start]
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("removed lines:", removed)
