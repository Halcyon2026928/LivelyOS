# -*- utf-8 -*-
"""照官方补：notifyMiniRunWhenFloatAdd + exeAddFloatView 的 flag==15 / type==1 分支。"""
import io

# ---------- 1) FloatHandleController.notifyMiniRunWhenFloatAdd ----------
P1 = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P1, encoding='utf-8').read()

if '.method public notifyMiniRunWhenFloatAdd(I)V' not in s:
    anchor = ".method public getFloatInfoSize()I\n"
    assert s.count(anchor) == 1
    newm = """.method public notifyMiniRunWhenFloatAdd(I)V
    .registers 5

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v0, v0, Lcom/android/server/wm/ActivityTaskManagerService;->mRootWindowContainer:Lcom/android/server/wm/RootWindowContainer;

    const/4 v1, 0x0

    invoke-virtual {v0, p1, v1}, Lcom/android/server/wm/RootWindowContainer;->anyTaskForId(II)Lcom/android/server/wm/Task;

    move-result-object v0

    if-eqz v0, :cond_nm_run_end

    const/4 v1, 0x0

    invoke-static {v1}, Lcom/android/server/wm/FlexibleWindowManagerService;->getInstance(Ljava/lang/Object;)Lcom/android/server/wm/FlexibleWindowManagerService;

    move-result-object v1

    invoke-virtual {v1}, Lcom/android/server/wm/FlexibleWindowManagerService;->getFlexibleTaskController()Lcom/android/server/wm/FlexibleTaskController;

    move-result-object v1

    const/16 v2, 0x3f1

    invoke-virtual {v1, v0, v2}, Lcom/android/server/wm/FlexibleTaskController;->notifySystemEvent(Lcom/android/server/wm/Task;I)V

    :cond_nm_run_end
    return-void
.end method

"""
    s = s.replace(anchor, newm + anchor)
    io.open(P1, 'w', encoding='utf-8').write(s)
    print('added notifyMiniRunWhenFloatAdd')
else:
    print('notifyMiniRunWhenFloatAdd already present')

# ---------- 2) FloatHandleViewManager.exeAddFloatView ----------
P2 = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
t = io.open(P2, encoding='utf-8').read()

old = """    const/4 v1, 0x2

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V
"""
new = """    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v1

    if-eqz v1, :cond_lv_state_std

    const/16 v1, 0xf

    if-ne p2, v1, :cond_lv_state_std

    const/4 v1, 0x4

    const/4 v2, 0x1

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V

    goto :lv_state_done

    :cond_lv_state_std
    const/4 v1, 0x2

    const/4 v2, 0x1

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V

    :lv_state_done
"""
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new)

old2 = """    .line 181
    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->addView()V

    .line 183
    :cond_6b
    return-void
.end method
"""
new2 = """    .line 181
    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->addView()V

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v1

    if-eqz v1, :cond_6b

    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getLastPendingInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v0

    if-eqz v0, :cond_6b

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v2, 0x1

    if-ne v1, v2, :cond_6b

    iget v0, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v1

    invoke-virtual {v1, v0}, Lcom/android/server/wm/FloatHandleController;->notifyMiniRunWhenFloatAdd(I)V

    .line 183
    :cond_6b
    return-void
.end method
"""
assert t.count(old2) == 1, t.count(old2)
t = t.replace(old2, new2)

io.open(P2, 'w', encoding='utf-8').write(t)
print('patched exeAddFloatView')
