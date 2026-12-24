# -*- coding: utf-8 -*-
# 探针2：showView 内部状态（mState / mNeedSkipRemoveAnim / 是否提前 return）+ tapUp 入参
import io

LM = 'work/audit_lively4/com/android/server/wm/floathandle/LivelyFloatHandleViewManager.smali'
WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'

# --- showView 入口：打状态 ---
t = io.open(LM, encoding='utf-8').read()
assert 'showView entry' not in t
t = t.replace('''    .line 230
    .local p2, "infos":Ljava/util/List;, "Ljava/util/List<Lcom/android/server/wm/floathandle/FloatHandleInfo;>;"
''', '''    .line 230
    .local p2, "infos":Ljava/util/List;, "Ljava/util/List<Lcom/android/server/wm/floathandle/FloatHandleInfo;>;"
    const-string v0, "LivelyPort"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "showView entry state="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget v2, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mState:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, " skip="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget-boolean v2, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mNeedSkipRemoveAnim:Z

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, " target="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    iget-object v2, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mTarget:Lcom/android/server/wm/floathandle/IView;

    if-nez v2, :cond_probe_null

    const-string v2, "null"

    goto :goto_probe_append

    :cond_probe_null
    const-string v2, "set"

    :goto_probe_append
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
''', 1)

# 早退点：isInAnim/skip 分支 return 前
t = t.replace('''    .line 234
    .end local v0    # "animator":Landroid/animation/Animator;
    :cond_68
    :goto_68
    return-void''', '''    .line 234
    .end local v0    # "animator":Landroid/animation/Animator;
    :cond_68
    :goto_68
    const-string v0, "LivelyPort"

    const-string v1, "showView early-return (inAnim or skip)"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void''', 1)

# 已 attach 早退
t = t.replace('''    .line 237
    return-void
''', '''    .line 237
    const-string v0, "LivelyPort"

    const-string v1, "showView early-return (already attached)"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
''', 1)

# addView 后
t = t.replace('''    invoke-interface {v0, v1, v2}, Landroid/view/WindowManager;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
''', '''    invoke-interface {v0, v1, v2}, Landroid/view/WindowManager;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const-string v0, "LivelyPort"

    const-string v1, "showView addView ok"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
''', 1)

io.open(LM, 'w', encoding='utf-8', newline='\n').write(t)

# --- tapUp 入参 ---
t = io.open(WM, encoding='utf-8').read()
t = t.replace('''    const-string v1, "tapUp enter"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
''', '''    const-string v1, "tapUp enter"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    const-string v1, "tapUp mgr="

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    iget-object v3, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v3, :cond_mgr_set

    const-string v3, "null"

    goto :goto_mgr_ap

    :cond_mgr_set
    const-string v3, "set"

    :goto_mgr_ap
    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v0, v2}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
''', 1)
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('probe2 ok')
