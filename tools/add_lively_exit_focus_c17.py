# -*- coding: utf-8 -*-
# 在 3 参 addFloatHandle(...IZ) 的 lively 收球块里，补调 C17 官方
# FlexibleTaskController.updateFocusWhenExitFlexibleTask(task)
import io

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"

with io.open(P, "r", encoding="utf-8", newline="") as f:
    src = f.read()

print("CRLF 行数 =", src.count("\r\n"))

mstart = src.find(".method public addFloatHandle(Lcom/android/server/wm/floathandle/FloatHandleInfo;IZ)V")
assert mstart > 0, "找不到 3 参 addFloatHandle"

anchor = (
    "    .line 368\n"
    "    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;\n"
    "\n"
    "    invoke-direct {p0, v1, v0}, Lcom/android/server/wm/FloatHandleController;->updateFocusToNextApp(Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/Task;)V\n"
)

idx = src.find(anchor, mstart)
assert idx > 0, "3 参方法体内找不到锚点"
# 3 参方法体内锚点必须唯一
assert src.find(anchor, idx + 1) == -1 or src.find(anchor, idx + 1) > src.find(".end method", mstart)

add = (
    "\n"
    "    .line 369\n"
    "    invoke-static {v0}, Lcom/android/server/wm/FlexibleWindowManagerService;->getInstance(Ljava/lang/Object;)Lcom/android/server/wm/FlexibleWindowManagerService;\n"
    "\n"
    "    move-result-object v1\n"
    "\n"
    "    invoke-virtual {v1}, Lcom/android/server/wm/FlexibleWindowManagerService;->getFlexibleTaskController()Lcom/android/server/wm/FlexibleTaskController;\n"
    "\n"
    "    move-result-object v1\n"
    "\n"
    "    if-eqz v1, :cond_lively_focus_task\n"
    "\n"
    "    invoke-virtual {v1, v0}, Lcom/android/server/wm/FlexibleTaskController;->updateFocusWhenExitFlexibleTask(Lcom/android/server/wm/Task;)V\n"
)

out = src[:idx + len(anchor)] + add + src[idx + len(anchor):]
with io.open(P, "w", encoding="utf-8", newline="") as f:
    f.write(out)

print("新增行数 =", add.count("\n"))
print("删除行数 = 0")