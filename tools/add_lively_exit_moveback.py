# -*- coding: utf-8 -*-
# 收球收尾（resetWhenEndExit）对 lively 球里的任务执行 C17 官方 Task.moveToBack(reason, null)
# 目的：清 alwaysOnTop + 排到桌面之后 + 更新 lastFocusedRootTask，
# 避免被收球任务在别的应用返回后被 positionChildTaskAt 顶成 currentTask。
import io

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"

with io.open(P, "r", encoding="utf-8", newline="") as f:
    src = f.read()

print("CRLF 行数 =", src.count("\r\n"))

mstart = src.find(".method private resetWhenEndExit(IILcom/android/server/wm/Task;)V")
assert mstart > 0, "找不到 resetWhenEndExit"

anchor = (
    "    .line 16658\n"
    "    const/4 v1, 0x0\n"
    "\n"
    "    if-eqz p3, :cond_4c\n"
)

idx = src.find(anchor, mstart)
assert idx > 0, "方法体内找不到锚点"

add = (
    "\n"
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;\n"
    "\n"
    "    move-result-object v4\n"
    "\n"
    "    iget v5, p3, Lcom/android/server/wm/Task;->mTaskId:I\n"
    "\n"
    "    invoke-virtual {v4, v5}, Lcom/android/server/wm/FloatHandleController;->isLively(I)Z\n"
    "\n"
    "    move-result v4\n"
    "\n"
    "    if-eqz v4, :cond_lively_ball_back\n"
    "\n"
    "    const-string v4, \"lively_exit_to_ball\"\n"
    "\n"
    "    const/4 v5, 0x0\n"
    "\n"
    "    invoke-virtual {p3, v4, v5}, Lcom/android/server/wm/Task;->moveToBack(Ljava/lang/String;Lcom/android/server/wm/Task;)V\n"
    "\n"
    "    :cond_lively_ball_back\n"
)

out = src[:idx + len(anchor)] + add + src[idx + len(anchor):]
with io.open(P, "w", encoding="utf-8", newline="") as f:
    f.write(out)

print("新增行数 =", add.count("\n"))
print("删除行数 = 0")