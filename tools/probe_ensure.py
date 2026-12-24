# -*- coding: utf-8 -*-
# ensureLively 精确探针：mgr / atms / isSupportLivelyUI 三个值一次打全
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()
i = t.index('.method private ensureLively()V')
j = t.index('.end method', i) + len('.end method')

body = '''.method private ensureLively()V
    .registers 6

    const-string v0, "LivelyPort"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "ensureLively mgr="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-nez v2, :cond_m1

    const-string v2, "null"

    goto :goto_m2

    :cond_m1
    const-string v2, "set"

    :goto_m2
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, " atms="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    if-nez v2, :cond_a1

    const-string v2, "null"

    goto :goto_a2

    :cond_a1
    const-string v2, "set"

    :goto_a2
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, " support="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    if-eqz v0, :cond_end

    new-instance v1, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-direct {v1, v2, v0, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V

    iput-object v1, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    const-string v0, "LivelyPort"

    const-string v1, "ensureLively created"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    :cond_end
    return-void
.end method'''

t = t[:i] + body + t[j:]
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('ensureLively probe ok')
