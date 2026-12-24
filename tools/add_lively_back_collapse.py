# -*- coding: utf-8 -*-
"""桌面 + 有 lively 卡片时，返回键 = 收起坞窗并吃掉事件（与上滑手势收起同一条链路 hideLivelyPanel）。
   只挂在 QuickBackInputPolicy.interceptKeyEventToLauncherIfNeed 入口，条件是「top 全屏窗的任务是 home」，
   其它应用场景（前台不是桌面）不触发。"""
import io

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\QuickBackInputPolicy.smali"

src = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in src else "\n"

anchor = NL.join([
    "    .param p1, \"event\"    # Landroid/view/KeyEvent;",
    "",
    "    .line 284",
    "",
])
print("锚点命中 =", src.count(anchor))
assert src.count(anchor) == 1, "锚点不唯一或不存在"

gate_lines = [
    "    .param p1, \"event\"    # Landroid/view/KeyEvent;",
    "",
    "    invoke-virtual/range {p1 .. p1}, Landroid/view/KeyEvent;->getKeyCode()I",
    "",
    "    move-result v0",
    "",
    "    const/4 v1, 0x4",
    "",
    "    if-ne v0, v1, :cond_lively_back_collapse",
    "",
    "    invoke-virtual/range {p1 .. p1}, Landroid/view/KeyEvent;->getAction()I",
    "",
    "    move-result v0",
    "",
    "    if-eqz v0, :cond_lively_back_do",
    "",
    "    const/4 v1, 0x1",
    "",
    "    if-ne v0, v1, :cond_lively_back_collapse",
    "",
    "    :cond_lively_back_do",
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v0",
    "",
    "    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I",
    "",
    "    move-result v0",
    "",
    "    if-gtz v0, :cond_lively_back_collapse",
    "",
    "    invoke-direct/range {p0 .. p0}, Lcom/android/server/wm/QuickBackInputPolicy;->getTopFullscreenOpaqueWindow()Lcom/android/server/wm/WindowState;",
    "",
    "    move-result-object v0",
    "",
    "    if-eqz v0, :cond_lively_back_collapse",
    "",
    "    invoke-virtual {v0}, Lcom/android/server/wm/WindowState;->getTask()Lcom/android/server/wm/Task;",
    "",
    "    move-result-object v0",
    "",
    "    if-eqz v0, :cond_lively_back_collapse",
    "",
    "    invoke-virtual {v0}, Lcom/android/server/wm/Task;->isActivityTypeHome()Z",
    "",
    "    move-result v0",
    "",
    "    if-nez v0, :cond_lively_back_collapse",
    "",
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v0",
    "",
    "    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->hideLivelyPanel()V",
    "",
    "    const/4 v0, 0x1",
    "",
    "    return v0",
    "",
    "    :cond_lively_back_collapse",
    "    .line 284",
    "",
]
gate = NL.join(gate_lines)
src = src.replace(anchor, gate, 1)
io.open(P, "w", encoding="utf-8", newline="").write(src)
print("新增行 =", len(gate_lines) - 2, "删除行 = 0")

chk = io.open(P, encoding="utf-8").read()
assert chk.count("cond_lively_back_collapse") == 6, chk.count("cond_lively_back_collapse")
print("复核通过：门出现 6 处引用")