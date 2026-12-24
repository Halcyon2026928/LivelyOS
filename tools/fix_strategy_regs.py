# -*- coding: utf-8 -*-
import io

p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali"
s = io.open(p, encoding="utf-8").read()

# 1) 修正 helper：无参实例方法里 this 是最后一个寄存器，改用 .registers 9 + v8
helper_old = """.method private needRunResize()V
    .registers 8

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v0

    iget-object v1, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    iget v1, v1, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v0

    if-eqz v0, :cond_end

    iget-object v0, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v2

    iget-object v3, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    iget-object v3, v3, Lcom/android/server/wm/Task;->mAtmService:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v4, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mGlobalLock:Lcom/android/server/wm/WindowManagerGlobalLock;

    monitor-enter v4

    :try_start_nr
    iget-object v5, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    const/4 v6, 0x2

    const/4 v7, 0x0

    invoke-virtual {v5, v2, v6, v7}, Lcom/android/server/wm/Task;->resize(Landroid/graphics/Rect;IZ)Z

    monitor-exit v4
    :try_end_nr
    .catchall {:try_start_nr .. :try_end_nr} :catchall_nr

    goto :cond_end

    :catchall_nr
    move-exception v0

    monitor-exit v4

    throw v0

    :cond_end
    return-void
.end method
"""

helper_new = """.method private needRunResize()V
    .registers 9

    move-object/from16 v8, p0

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v0

    iget-object v1, v8, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    iget v1, v1, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v0

    if-eqz v0, :cond_end

    iget-object v0, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v2

    iget-object v3, v8, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    iget-object v3, v3, Lcom/android/server/wm/Task;->mAtmService:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v4, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mGlobalLock:Lcom/android/server/wm/WindowManagerGlobalLock;

    monitor-enter v4

    :try_start_nr
    iget-object v5, v8, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mTask:Lcom/android/server/wm/Task;

    const/4 v6, 0x2

    const/4 v7, 0x0

    invoke-virtual {v5, v2, v6, v7}, Lcom/android/server/wm/Task;->resize(Landroid/graphics/Rect;IZ)Z

    monitor-exit v4
    :try_end_nr
    .catchall {:try_start_nr .. :try_end_nr} :catchall_nr

    goto :cond_end

    :catchall_nr
    move-exception v0

    monitor-exit v4

    throw v0

    :cond_end
    return-void
.end method
"""
assert s.count(helper_old) == 1, "helper anchor %d" % s.count(helper_old)
s = s.replace(helper_old, helper_new)

# 2) handleInfo 里 p0 -> v0（方法开头 v0 已保存 this）
blk_old = "    iget-boolean v13, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z"
assert s.count(blk_old) == 1, "info anchor %d" % s.count(blk_old)
s = s.replace(blk_old, "    iget-boolean v13, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z")

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("fixed")
