# -*- coding: utf-8 -*-
import sys

F = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
raw = open(F, "rb").read()
crlf = raw.count(b"\r\n"); lf = raw.count(b"\n") - crlf
nl = "\r\n" if crlf > lf else "\n"
txt = raw.decode("utf-8")
if nl == "\r\n":
    txt = txt.replace("\r\n", "\n")

a1 = """    const/4 v1, 0x1

    .line 2868
    invoke-virtual {p2}, Lcom/android/server/wm/Task;->getDisplayContent()Lcom/android/server/wm/DisplayContent;
"""
b1 = """    const/4 v1, 0x1

    invoke-interface {v0, v1}, Lcom/android/server/wm/ITaskExt;->setSkipFocus(Z)V

    .line 2868
    invoke-virtual {p2}, Lcom/android/server/wm/Task;->getDisplayContent()Lcom/android/server/wm/DisplayContent;
"""

a2 = """    const/4 v1, 0x0

    .line 2923
    invoke-virtual {p2}, Lcom/android/server/wm/Task;->getTopResumedActivity()Lcom/android/server/wm/ActivityRecord;
"""
b2 = """    const/4 v1, 0x0

    invoke-interface {v0, v1}, Lcom/android/server/wm/ITaskExt;->setSkipFocus(Z)V

    .line 2923
    invoke-virtual {p2}, Lcom/android/server/wm/Task;->getTopResumedActivity()Lcom/android/server/wm/ActivityRecord;
"""

for i, (a, b) in enumerate(((a1, b1), (a2, b2)), 1):
    c = txt.count(a)
    print("anchor%d match=%d" % (i, c))
    if c != 1:
        sys.exit(1)
    txt = txt.replace(a, b, 1)

open(F, "wb").write(txt.replace("\n", nl).encode("utf-8"))
print("新增 2 行 x2 处 = 每处 +2/-0")