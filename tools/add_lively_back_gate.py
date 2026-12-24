# -*- coding: utf-8 -*-
"""BackNavigationControllerExtImpl.shouldForceChangeTypeToCallBack(Task,ActivityRecord,Context)
   入口加 lively 门：currentTask 是球里的 lively 任务时直接返回 false，
   不再把 back 强制转成 callback/CLOSE 类型（避免 TRANSIT_ZOOM_CLOSE_TO_BACK 把卡片关掉）。"""
import io

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\BackNavigationControllerExtImpl.smali"

with io.open(P, "r", encoding="utf-8", newline="") as f:
    src = f.read()
NL = "\r\n" if "\r\n" in src else "\n"

anchor = NL.join([
    "    .line 520",
    "    move-object/from16 v0, p0",
    "",
])
print("锚点命中 =", src.count(anchor))
assert src.count(anchor) == 1

gate = NL.join([
    "    if-nez p1, :cond_lively_back_skip",
    "",
    "    invoke-virtual {p1}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-interface {v2}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-interface {v2}, Lcom/android/server/wm/ITaskExt;->isLively()Z",
    "",
    "    move-result v2",
    "",
    "    if-eqz v2, :cond_lively_back_skip",
    "",
    "    const/4 v2, 0x0",
    "",
    "    return v2",
    "",
    "    :cond_lively_back_skip",
    "    .line 520",
    "    move-object/from16 v0, p0",
    "",
])
src = src.replace(anchor, gate, 1)
with io.open(P, "w", encoding="utf-8", newline="") as f:
    f.write(src)
print("新增行 =", gate.count(NL) - 3, "删除行 = 0")

chk = io.open(P, encoding="utf-8").read()
assert chk.count("cond_lively_back_skip") == 2
assert chk.count(".method public shouldForceChangeTypeToCallBack(Lcom/android/server/wm/Task;Lcom/android/server/wm/ActivityRecord;Landroid/content/Context;)Z") == 1
print("复核通过")