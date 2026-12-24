# -*- coding: utf-8 -*-
# 彻底撤掉 resetWhenEndExit 里的 lively 退后台块（post 版），恢复到“退出移交焦点”源码状态
import io, os

P = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
LAM = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController$$ExternalSyntheticLambdaLivelyBallBack.smali"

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

n = src.count(block)
print("待删块命中 =", n)
assert n == 1, "块不唯一"

out = src.replace(block, "", 1)
with io.open(P, "w", encoding="utf-8", newline="") as f:
    f.write(out)
print("删除行数 =", block.count("\n"))

if os.path.exists(LAM):
    os.remove(LAM)
    print("已永久删除合成类文件")
else:
    print("合成类文件不存在")