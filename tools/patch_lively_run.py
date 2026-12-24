# -*- coding: utf-8 -*-
"""C17 补「后台运行」链路：FloatHandleInfo.type / FlexibleTaskInfo.originLaunchBounds /
ExitFlexibleTaskToFloatStrategy.needRun / FlexibleTaskController case 2006"""
import io, os, sys

WM = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
def load(p):
    return io.open(p, encoding="utf-8").read()
def save(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)
def rep(s, old, new, tag):
    n = s.count(old)
    assert n == 1, "%s: anchor hits=%d" % (tag, n)
    return s.replace(old, new)

# ---------------- FloatHandleInfo ----------------
p = os.path.join(WM, "floathandle", "FloatHandleInfo.smali")
s = load(p)
if "-->type:I" not in s:
    s = rep(s, ".field public taskId:I\n", ".field public taskId:I\n\n.field public type:I\n", "FHI.type")
    save(p, s)
    print("[1] FloatHandleInfo: +1 field  type:I")
else:
    print("[1] FloatHandleInfo: type field already exists")

# ---------------- FlexibleTaskInfo ----------------
p = os.path.join(WM, "FlexibleTaskInfo.smali")
s = load(p)
if "mOriginLaunchBounds" not in s:
    s = rep(s, ".field private mLaunchBounds:Landroid/graphics/Rect;\n",
             ".field private mLaunchBounds:Landroid/graphics/Rect;\n\n.field private mOriginLaunchBounds:Landroid/graphics/Rect;\n",
             "FTI.field")
    block = """.method public getOriginLaunchBounds()Landroid/graphics/Rect;
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/FlexibleTaskInfo;->mOriginLaunchBounds:Landroid/graphics/Rect;

    return-object v0
.end method

.method public setOriginLaunchBounds(Landroid/graphics/Rect;)V
    .registers 2
    .param p1, "originLaunchBounds"    # Landroid/graphics/Rect;

    iput-object p1, p0, Lcom/android/server/wm/FlexibleTaskInfo;->mOriginLaunchBounds:Landroid/graphics/Rect;

    return-void
.end method

"""
    s = rep(s, ".method public getRatio()F\n", block + ".method public getRatio()F\n", "FTI.methods")
    save(p, s)
    print("[2] FlexibleTaskInfo: +1 field mOriginLaunchBounds, +2 methods get/setOriginLaunchBounds (13 lines)")
else:
    print("[2] FlexibleTaskInfo: already patched")

# ---------------- ExitFlexibleTaskToFloatStrategy ----------------
p = os.path.join(WM, "ExitFlexibleTaskToFloatStrategy.smali")
s = load(p)
if "mNeedRun" in s:
    print("[3] Strategy: already patched, skip")
else:
    # field
    s = rep(s, ".field private mStartBounds:Landroid/graphics/Rect;\n",
             ".field private mStartBounds:Landroid/graphics/Rect;\n\n.field private mNeedRun:Z\n", "ST.field")
    # ctor init
    s = rep(s,
            "    iput-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mFloatRecoverUseUserPos:Z\n",
            "    iput-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mFloatRecoverUseUserPos:Z\n\n    iput-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n",
            "ST.ctor")
    # accessors
    acc = """.method public getNeedRun()Z
    .registers 2

    iget-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z

    return v0
.end method

.method public setNeedRun(Z)V
    .registers 2
    .param p1, "needRun"    # Z

    iput-boolean p1, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z

    return-void
.end method

"""
    s = rep(s, ".method public getSide()I\n", acc + ".method public getSide()I\n", "ST.acc")

    # helper: resize task to launchBounds under lock
    helper = """.method private needRunResize()V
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
    s = rep(s, ".method private getFloatHandleInfo(", helper + ".method private getFloatHandleInfo(", "ST.helper")

    # handleEvent: noAnimation 分支加 needRun 跳过 exit
    s = rep(s,
            "    if-eqz v0, :cond_36\n\n    .line 226\n",
            "    if-eqz v0, :cond_36\n\n    iget-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n\n    if-eqz v0, :lively_skip_exit\n\n    .line 226\n",
            "ST.handleEvent.gate")
    s = rep(s,
            "    invoke-virtual {v0, v2, v1, v3, v4}, Lcom/android/server/wm/FlexibleTaskController;->exitFlexibleTask(Lcom/android/server/wm/Task;ZII)V\n\n    .line 227\n",
            "    invoke-virtual {v0, v2, v1, v3, v4}, Lcom/android/server/wm/FlexibleTaskController;->exitFlexibleTask(Lcom/android/server/wm/Task;ZII)V\n\n    :lively_skip_exit\n    .line 227\n",
            "ST.handleEvent.label")

    # StartInner: needRun 时不 pause
    s = rep(s,
            "    .line 372\n    if-nez p4, :cond_77\n",
            "    .line 372\n    if-eqz p4, :cond_77\n\n    iget-boolean v2, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n\n    if-eqz v2, :cond_77\n",
            "ST.start.gate")

    # EndInner: needRun 时不 exit，改 resize
    s = rep(s,
            "    :cond_12\n    const/16 v0, 0x10\n\n    if-eqz p1, :cond_30\n",
            "    :cond_12\n    const/16 v0, 0x10\n\n    iget-boolean v2, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n\n    if-eqz v2, :lively_end_skip\n\n    if-eqz p1, :cond_30\n",
            "ST.end.gate")
    s = rep(s,
            "    :cond_37\n    :goto_37\n",
            "    :lively_end_skip\n    invoke-direct {p0}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->needRunResize()V\n\n    :cond_37\n    :goto_37\n",
            "ST.end.label")
    # caption 可见性
    s = rep(s,
            "    .line 409\n    if-eqz p1, :cond_93\n",
            "    .line 409\n    if-eqz p1, :cond_93\n\n    iget-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n\n    if-eqz v0, :cond_93\n",
            "ST.end.caption")
    # resetPauseState
    s = rep(s,
            "    .line 412\n    :cond_93\n    if-nez p3, :cond_bd\n",
            "    .line 412\n    :cond_93\n    if-nez p3, :cond_bd\n\n    iget-boolean v0, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z\n\n    if-eqz v0, :cond_bd\n",
            "ST.end.pause")

    # getFloatHandleInfo: needRun 时记 origin、launchBounds 外移 4000、type=1
    blk = """    .line 526
    iget-boolean v13, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z

    if-eqz v13, :cond_16b

    iget-object v13, v5, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    new-instance v14, Landroid/graphics/Rect;

    invoke-virtual {v13}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v15

    invoke-direct {v14, v15}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v13, v14}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V

    invoke-virtual {v13}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v14

    const/16 v15, 0xfa0

    const/4 v13, 0x0

    invoke-virtual {v14, v15, v13}, Landroid/graphics/Rect;->offset(II)V

    const/4 v13, 0x1

    iput v13, v5, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

"""
    s = rep(s,
            "    .line 525\n    .end local v4    # \"flexibleInfoManager\":Lcom/android/server/wm/IOplusFlexibleInfoManager;\n",
            "    .line 525\n    .end local v4    # \"flexibleInfoManager\":Lcom/android/server/wm/IOplusFlexibleInfoManager;\n\n" + blk,
            "ST.handinfo")
    save(p, s)
    print("[3] Strategy: +1 field, +2 accessor methods, +1 helper method, 6 处分支改写, 1 处 handleInfo 改写")

# ---------------- FlexibleTaskController: case 2006 ----------------
p = os.path.join(WM, "FlexibleTaskController.smali")
s = load(p)
if ":sswitch_lively" in s:
    print("[4] Controller: already patched")
else:
    s = rep(s, "        0x7d4 -> :sswitch_13e\n",
             "        0x7d4 -> :sswitch_13e\n        0x7d6 -> :sswitch_lively\n", "CT.table")
    case = """    .line 14803
    :sswitch_lively
    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v12

    invoke-virtual {v12, v7}, Lcom/android/server/wm/FloatHandleController;->isSupporLivelyWithToast(Lcom/android/server/wm/Task;)Z

    move-result v12

    if-nez v12, :cond_lively_support

    const-string v12, "FlexibleTaskController"

    const-string v11, "not support mini run"

    invoke-static {v12, v11}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I

    goto/16 :goto_1f1

    :cond_lively_support
    new-instance v10, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;

    invoke-virtual {v7}, Lcom/android/server/wm/Task;->getBounds()Landroid/graphics/Rect;

    move-result-object v12

    invoke-direct {v10, v7, v14, v12}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;-><init>(Lcom/android/server/wm/Task;ZLandroid/graphics/Rect;)V

    invoke-virtual {v10, v15}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->setNeedRun(Z)V

    const/4 v12, 0x2

    invoke-virtual {v10, v12}, Lcom/android/server/wm/AbsFlexibleTaskExitStrategy;->setSourceFrom(I)V

    invoke-virtual {v10}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->handleEvent()Z

    goto/16 :goto_1f1

"""
    s = rep(s, "    .line 14771\n    :sswitch_c5\n", case + "    .line 14771\n    :sswitch_c5\n", "CT.case")
    save(p, s)
    print("[4] Controller: +1 switch entry, +1 case 块（case 2006 -> 后台运行）")

print("done")
