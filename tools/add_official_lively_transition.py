# -*- coding: utf-8 -*-
# 照官方 A16 补 FlexibleTaskTransitionController 的 lively 保护（4 处）
import io, sys

F = r'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskTransitionController.smali'
NL = '\r\n'

def B(*lines):
    """把指令行拼成 smali 块（指令间空行）"""
    return NL.join(lines) + NL

def ins(name, anchor, block, src):
    n = src.count(anchor)
    print('%-28s anchor_hits=%d' % (name, n))
    if n != 1:
        print('  ANCHOR_FAIL -> 中止')
        sys.exit(1)
    return src.replace(anchor, anchor + block, 1)

with io.open(F, 'r', encoding='utf-8', newline='') as fh:
    src = fh.read()

if 'cond_lively_xchg' in src:
    print('ALREADY_PATCHED')
    sys.exit(0)

total_added = 0

# ---------- A: handleExchangeWhenToFullTransitionFinish 的 lively 分支 ----------
anchorA = (
    ':cond_31' + NL +
    '    invoke-virtual {v0}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-interface {v1}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    const/4 v3, 0x0' + NL + NL +
    '    invoke-interface {v1, v3}, Lcom/android/server/wm/ITaskExt;->setFullTaskChangingToMini(Z)V'
)
blockA = (
    NL +
    '    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-virtual {v1}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z' + NL + NL +
    '    move-result v1' + NL + NL +
    '    if-eqz v1, :cond_lively_xchg' + NL + NL +
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-virtual {v1}, Lcom/android/server/wm/FloatHandleController;->getPendingFloatHandleInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    if-eqz v1, :cond_lively_xchg' + NL + NL +
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-virtual {v1}, Lcom/android/server/wm/FloatHandleController;->getPendingFloatHandleInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    iget v1, v1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I' + NL + NL +
    '    iget v3, v0, Lcom/android/server/wm/Task;->mTaskId:I' + NL + NL +
    '    if-ne v1, v3, :cond_lively_xchg' + NL + NL +
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-virtual {v1, v0}, Lcom/android/server/wm/FloatHandleController;->onExchangeFinishTransition(Lcom/android/server/wm/Task;)V' + NL + NL +
    '    return-void' + NL + NL +
    '    :cond_lively_xchg'
)
# 插到 anchor 之前（:cond_31 之后紧跟原代码）
n = src.count(anchorA)
print('%-28s anchor_hits=%d' % ('A/exchangeFinish', n))
if n != 1:
    print('  ANCHOR_FAIL')
    sys.exit(1)
src = src.replace(anchorA, ':cond_31' + NL + blockA + NL + anchorA[len(':cond_31' + NL):], 1)
total_added += blockA.count(NL)

# ---------- B: handleFlexibleTaskMaximizing 尾部 lively ----------
anchorB = ':goto_f1' + NL + '    return-void'
blockB = (
    NL +
    '    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    invoke-virtual {v1}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z' + NL + NL +
    '    move-result v1' + NL + NL +
    '    if-eqz v1, :cond_lively_max' + NL + NL +
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    iget v3, p2, Lcom/android/server/wm/Task;->mTaskId:I' + NL + NL +
    '    invoke-virtual {v1, v3}, Lcom/android/server/wm/FloatHandleController;->removeLivelyOpenRect(I)Landroid/graphics/Rect;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    if-eqz v1, :cond_lively_max_rect' + NL + NL +
    '    const-string v3, "FlexibleTaskTransitionController"' + NL + NL +
    '    const-string v4, "skipCurrentOrAdjustChange isLivelyToFullScreen"' + NL + NL +
    '    invoke-static {v3, v4}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I' + NL + NL +
    '    const-string v3, "flexible_task_embedded_bounds"' + NL + NL +
    '    invoke-virtual {p3, v3, v1}, Landroid/os/Bundle;->putParcelable(Ljava/lang/String;Landroid/os/Parcelable;)V' + NL + NL +
    '    :cond_lively_max_rect' + NL +
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    iget v3, p2, Lcom/android/server/wm/Task;->mTaskId:I' + NL + NL +
    '    invoke-virtual {v1, v3}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;' + NL + NL +
    '    move-result-object v1' + NL + NL +
    '    :cond_lively_max' + NL
)
n = src.count(anchorB)
print('%-28s anchor_hits=%d' % ('B/maximizingTail', n))
if n != 1:
    print('  ANCHOR_FAIL')
    sys.exit(1)
src = src.replace(anchorB, '    :goto_f1' + NL + blockB + NL + '    return-void', 1)
total_added += blockB.count(NL)

# ---------- D2: finishTransition 里释放 lively leash/snapshot ----------
anchorD2 = ('    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setFlexibleTaskScaleIconSize(I)V' + NL + NL +
            '    .line 2169')
blockD2 = (
    NL +
    '    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-virtual {v5}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z' + NL + NL +
    '    move-result v5' + NL + NL +
    '    if-eqz v5, :cond_lively_release' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskExt;->getLivelyLeash()Landroid/view/SurfaceControl;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    if-eqz v5, :cond_lively_release_leash' + NL + NL +
    '    invoke-static {v5}, Lcom/android/server/wm/FlexibleWindowUtils;->isSurfaceValid(Landroid/view/SurfaceControl;)Z' + NL + NL +
    '    move-result v14' + NL + NL +
    '    if-eqz v14, :cond_lively_release_leash' + NL + NL +
    '    invoke-virtual {v10, v5}, Landroid/view/SurfaceControl$Transaction;->remove(Landroid/view/SurfaceControl;)Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    :cond_lively_release_leash' + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    const/4 v14, 0x0' + NL + NL +
    '    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setLivelyLeash(Landroid/view/SurfaceControl;)V' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskExt;->getLivelySnapShot()Landroid/view/SurfaceControl;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    if-eqz v5, :cond_lively_release_snap' + NL + NL +
    '    invoke-static {v5}, Lcom/android/server/wm/FlexibleWindowUtils;->isSurfaceValid(Landroid/view/SurfaceControl;)Z' + NL + NL +
    '    move-result v14' + NL + NL +
    '    if-eqz v14, :cond_lively_release_snap' + NL + NL +
    '    invoke-virtual {v10, v5}, Landroid/view/SurfaceControl$Transaction;->remove(Landroid/view/SurfaceControl;)Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    :cond_lively_release_snap' + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    const/4 v14, 0x0' + NL + NL +
    '    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setLivelySnapShot(Landroid/view/SurfaceControl;)V' + NL + NL +
    '    :cond_lively_release' + NL
)
n = src.count(anchorD2)
print('%-28s anchor_hits=%d' % ('D2/release', n))
if n != 1:
    print('  ANCHOR_FAIL')
    sys.exit(1)
src = src.replace(anchorD2, '    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setFlexibleTaskScaleIconSize(I)V' + NL + blockD2 + NL + '    .line 2169', 1)
total_added += blockD2.count(NL)

# ---------- D3: finishTransition 里 lively maximizing 的 leash/snapshot 释放 ----------
anchorD3 = ':cond_88e' + NL + '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;'
blockD3 = (
    NL +
    '    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-virtual {v5}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z' + NL + NL +
    '    move-result v5' + NL + NL +
    '    if-eqz v5, :cond_lively_max3' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskExt;->isFlexibleTaskLivelyMaximizing()Z' + NL + NL +
    '    move-result v5' + NL + NL +
    '    if-eqz v5, :cond_lively_max3' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskExt;->getLivelyLeash()Landroid/view/SurfaceControl;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    if-eqz v5, :cond_lively_max3_leash' + NL + NL +
    '    invoke-static {v5}, Lcom/android/server/wm/FlexibleWindowUtils;->isSurfaceValid(Landroid/view/SurfaceControl;)Z' + NL + NL +
    '    move-result v14' + NL + NL +
    '    if-eqz v14, :cond_lively_max3_leash' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getSyncTransaction()Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    move-result-object v14' + NL + NL +
    '    invoke-virtual {v14, v5}, Landroid/view/SurfaceControl$Transaction;->remove(Landroid/view/SurfaceControl;)Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    :cond_lively_max3_leash' + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    const/4 v14, 0x0' + NL + NL +
    '    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setLivelyLeash(Landroid/view/SurfaceControl;)V' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskExt;->getLivelySnapShot()Landroid/view/SurfaceControl;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    if-eqz v5, :cond_lively_max3_snap' + NL + NL +
    '    invoke-static {v5}, Lcom/android/server/wm/FlexibleWindowUtils;->isSurfaceValid(Landroid/view/SurfaceControl;)Z' + NL + NL +
    '    move-result v14' + NL + NL +
    '    if-eqz v14, :cond_lively_max3_snap' + NL + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getSyncTransaction()Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    move-result-object v14' + NL + NL +
    '    invoke-virtual {v14, v5}, Landroid/view/SurfaceControl$Transaction;->remove(Landroid/view/SurfaceControl;)Landroid/view/SurfaceControl$Transaction;' + NL + NL +
    '    :cond_lively_max3_snap' + NL +
    '    invoke-virtual {v4}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    invoke-interface {v5}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;' + NL + NL +
    '    move-result-object v5' + NL + NL +
    '    const/4 v14, 0x0' + NL + NL +
    '    invoke-interface {v5, v14}, Lcom/android/server/wm/ITaskExt;->setLivelySnapShot(Landroid/view/SurfaceControl;)V' + NL + NL +
    '    :cond_lively_max3' + NL
)
n = src.count(anchorD3)
print('%-28s anchor_hits=%d' % ('D3/maximizingRelease', n))
if n != 1:
    print('  ANCHOR_FAIL')
    sys.exit(1)
src = src.replace(anchorD3, ':cond_88e' + blockD3 + anchorD3[len(':cond_88e' + NL):], 1)
total_added += blockD3.count(NL)

with io.open(F, 'w', encoding='utf-8', newline='') as fh:
    fh.write(src)

print('added_lines_total=%d removed_lines=0' % total_added)
print('OK')