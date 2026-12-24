# -*- coding: utf-8 -*-
# 修正 ensureLively 判断反向的 bug（if-eqz -> if-nez / 已存在才跳过）
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()
i = t.index('.method private ensureLively()V')
j = t.index('.end method', i) + len('.end method')

body = '''.method private ensureLively()V
    .registers 6

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-nez v0, :cond_create

    goto :cond_end

    :cond_create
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
print('ensureLively fixed')
