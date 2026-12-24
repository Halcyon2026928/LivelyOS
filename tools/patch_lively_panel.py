# -*- coding: utf-8 -*-
# 补 C17 FloatHandleViewManager 的 lively 面板委托层 + FloatHandleView 单任务 lively 分支
import io, os, sys

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
FV = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleView.smali'
LM = 'com/android/server/wm/floathandle/LivelyFloatHandleViewManager;'
FHI = 'com/android/server/wm/floathandle/FloatHandleInfo;'
VM = 'com/android/server/wm/floathandle/FloatHandleViewManager;'

def rd(p):
    return io.open(p, encoding='utf-8').read()

def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)

def sub1(t, old, new, tag):
    n = t.count(old)
    assert n == 1, '[%s] anchor count=%d' % (tag, n)
    return t.replace(old, new)

# ---------- 1. FloatHandleViewManager ----------
t = rd(WM)
added_m = []
if 'mLivelyFloatHandleViewManager' in t:
    print('manager already patched, skip')
else:
    t = sub1(t,
        '.field private mIconSide:I\n',
        '.field private mIconSide:I\n\n.field private mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;\n',
        'field')

    t = sub1(t,
'''    .line 61
    return-void
.end method''',
'''    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_lively_init_end

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    invoke-direct {v0, p1, p3, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V

    iput-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    :cond_lively_init_end
    return-void
.end method''',
        'ctor')

    methods = '''
.method public notifyItemChanged(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0, p1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->notifyItemChanged(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_end
    return-void
.end method

.method public notifyItemMoved(IILcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 4

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0, p1, p2, p3}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->notifyItemMoved(IILcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_end
    return-void
.end method

.method public notifyItemRemoved(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0, p1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->notifyItemRemoved(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_end
    return-void
.end method

.method public notifyItemInserted(ILcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 3

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0, p1, p2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->notifyItemInserted(ILcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_end
    return-void
.end method

.method public scrollToPosition(I)V
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0, p1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->scrollToPosition(I)V

    :cond_end
    return-void
.end method

.method public hideLivelyPanel()V
    .registers 1

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->hideView()V

    :cond_end
    return-void
.end method

.method public screenTurnedOn()V
    .registers 1

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->screenTurnedOn()V

    :cond_end
    return-void
.end method

.method public getLivelyRadius()I
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_zero

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->getLivelyRadius()I

    move-result v0

    return v0

    :cond_zero
    const/4 v0, 0x0

    return v0
.end method

.method public onFloatHandleViewSingleTapUp()V
    .registers 4

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;

    if-eqz v0, :cond_end

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfoList()Ljava/util/List;

    move-result-object v1

    if-eqz v1, :cond_end

    invoke-interface {v1}, Ljava/util/List;->isEmpty()Z

    move-result v2

    if-eqz v2, :cond_end

    const/4 v2, 0x0

    invoke-interface {v1, v2}, Ljava/util/List;->get(I)Ljava/lang/Object;

    move-result-object v2

    check-cast v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;

    if-eqz v2, :cond_end

    iget v2, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->side:I

    iget-object v3, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    invoke-virtual {v3, v2, v1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->showView(ILjava/util/List;)V

    :cond_end
    return-void
.end method
'''
    t = t.rstrip('\n') + '\n' + methods.strip('\n') + '\n'
    wr(WM, t)
    wr(WM, t)
    added_m = methods.count('\n.method')

# ---------- 2. FloatHandleView 单任务 lively 分支 ----------
t = rd(FV)
added_v = 0
if 'onFloatHandleViewSingleTapUp()V' in t:
    print('view already patched, skip')
else:
    t = sub1(t,
'''    .local v3, "infoListSize":I
    new-instance v4, Ljava/lang/StringBuilder;''',
'''    .local v3, "infoListSize":I

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v4

    if-eqz v4, :cond_lively_tap_end

    const/4 v4, 0x1

    if-ne v3, v4, :cond_lively_tap

    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v4

    invoke-virtual {v4}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getLivelyRunEnable()Z

    move-result v4

    if-eqz v4, :cond_lively_tap_end

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v4

    invoke-virtual {v4}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I

    move-result v4

    if-nez v4, :cond_lively_tap_end

    :cond_lively_tap
    const/4 v4, 0x1

    const-wide/16 v5, 0x32

    invoke-virtual {p0, v4, v5, v6}, Lcom/android/server/wm/floathandle/FloatHandleView;->switchToNewMode(IJ)V

    iget-object v4, p0, Lcom/android/server/wm/floathandle/FloatHandleView;->mFloatHandleManager:Lcom/android/server/wm/floathandle/FloatHandleViewManager;

    invoke-virtual {v4}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->onFloatHandleViewSingleTapUp()V

    const/4 v4, 0x1

    return v4

    :cond_lively_tap_end
    new-instance v4, Ljava/lang/StringBuilder;''',
        'view-tap')
    wr(FV, t)
    added_v = 25

print('FloatHandleViewManager +%d methods, FloatHandleView +%d lines' % (added_m, added_v))
