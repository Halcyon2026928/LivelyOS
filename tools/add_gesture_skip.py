# -*- coding: utf-8 -*-
import io

def edit(path, anchor, block, mode='after'):
    s=open(path,encoding='utf-8').read()
    assert s.count(anchor)==1, "锚点不唯一: %d"%s.count(anchor)
    idx=s.index(anchor)
    if mode=='after': new=s[:idx+len(anchor)]+block+s[idx+len(anchor):]
    else: new=s[:idx]+block+s[idx:]
    open(path,'w',encoding='utf-8',newline='\n').write(new)
    return block.count('\n')

# ---- 改动1：hideZoomWindow 0xc 分支，Panorama 之前先收卡片 ----
p1=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
a1="""    :cond_42
    :try_start_42
"""
b1="""
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v2

    invoke-virtual {v2}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupportAndEnable()Z

    move-result v2

    if-eqz v2, :cond_lively_panel

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v2

    invoke-virtual {v2}, Lcom/android/server/wm/FloatHandleController;->hideLivelyPanel()V

    :cond_lively_panel
"""
n1=edit(p1,a1,b1,'after')
print("FlexibleTaskController.smali 新增 %d 行 / 删除 0 行"%n1)

# ---- 改动2：Panorama 收迷你挑选任务处，跳过 lively ----
p2=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\PanoramaFoldAnimationExecutor.smali"
a2="""    .method private shouldSkipEarlyTaskChangeInfo(Lcom/android/server/wm/Task;Lcom/android/server/wm/PanoramaFoldAnimationController$PanoramaFoldAnimationState;)Z
    .registers 8
"""
b2="""
    iget v0, p1, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v1

    invoke-virtual {v1, v0}, Lcom/android/server/wm/FloatHandleController;->isLively(I)Z

    move-result v0

    if-eqz v0, :cond_lively_skip

    const-string v0, "PanoramaFoldAnimationExecutor"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "calculateTaskChangeInfo ignore lively task:"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I

    const/4 v0, 0x1

    return v0

    :cond_lively_skip
"""
n2=edit(p2,a2,b2,'after')
print("PanoramaFoldAnimationExecutor.smali 新增 %d 行 / 删除 0 行"%n2)