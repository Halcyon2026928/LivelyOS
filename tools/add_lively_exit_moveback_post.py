# -*- coding: utf-8 -*-
# 1) 撤掉 resetWhenEndExit 里当场执行的 moveToBack 块
# 2) 改为 post 到 FlexibleTaskController 的 handler，用合成 Runnable 延后执行
import io

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"

with io.open(P, "r", encoding="utf-8", newline="") as f:
    src = f.read()

block = (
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

n = src.count(block)
print("旧块命中 =", n)
assert n == 1

newblock = (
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
    "    invoke-virtual {p0}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleTaskHandler()Landroid/os/Handler;\n"
    "\n"
    "    move-result-object v4\n"
    "\n"
    "    new-instance v5, Lcom/android/server/wm/FlexibleTaskController$$ExternalSyntheticLambdaLivelyBallBack;\n"
    "\n"
    "    invoke-direct {v5, p3}, Lcom/android/server/wm/FlexibleTaskController$$ExternalSyntheticLambdaLivelyBallBack;-><init>(Lcom/android/server/wm/Task;)V\n"
    "\n"
    "    invoke-virtual {v4, v5}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z\n"
    "\n"
    "    :cond_lively_ball_back\n"
)

out = src.replace(block, newblock, 1)
with io.open(P, "w", encoding="utf-8", newline="") as f:
    f.write(out)

print("删除行数 =", block.count("\n"))
print("新增行数 =", newblock.count("\n"))