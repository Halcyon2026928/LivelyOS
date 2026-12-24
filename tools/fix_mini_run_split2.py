# -*- utf-8 -*-
"""把 notify 段收进独立静态方法，避免主方法寄存器类型抖动（上次 VerifyError 的教训）。"""
import io

P = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
t = io.open(P, encoding='utf-8').read()

old = """    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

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
"""
new = """    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getLastPendingInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v0

    invoke-static {v0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->flexwinNotifyMiniRun(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
"""
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new)

if '.method private static flexwinNotifyMiniRun(' not in t:
    helper = """.method private static flexwinNotifyMiniRun(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 4

    if-eqz p0, :fw_nmr_end

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :fw_nmr_end

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v2, 0x1

    if-ne v1, v2, :fw_nmr_end

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v0

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->notifyMiniRunWhenFloatAdd(I)V

    :fw_nmr_end
    return-void
.end method

"""
    t = t.rstrip() + "\n\n" + helper
io.open(P, 'w', encoding='utf-8').write(t)
print('refactored to helper')
