# -*- coding: utf-8 -*-
# 重写 tapUp：修正寄存器（原探针把 p0 覆盖了，.registers 指令位置也非法），并加“列表/管理器/showView 返回”探针
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()
i = t.index('.method public onFloatHandleViewSingleTapUp()V')
j = t.index('.end method', i) + len('.end method')

body = '''.method public onFloatHandleViewSingleTapUp()V
    .registers 6

    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V

    const-string v0, "LivelyPort"

    const-string v1, "tapUp enter"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    iget-object v1, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v1, :cond_mgr_null_lp

    const-string v0, "LivelyPort"

    const-string v1, "tapUp mgr=set"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    goto :goto_list_lp

    :cond_mgr_null_lp
    const-string v0, "LivelyPort"

    const-string v1, "tapUp mgr=null"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    :goto_list_lp
    iget-object v1, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v1, :cond_end_lp

    iget-object v1, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;

    if-eqz v1, :cond_end_lp

    invoke-virtual {v1}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfoList()Ljava/util/List;

    move-result-object v1

    if-eqz v1, :cond_list_null_lp

    invoke-interface {v1}, Ljava/util/List;->size()I

    move-result v2

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "tapUp list size="

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    const-string v0, "LivelyPort"

    invoke-static {v0, v3}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    if-nez v2, :cond_end_lp

    const/4 v2, 0x0

    invoke-interface {v1, v2}, Ljava/util/List;->get(I)Ljava/lang/Object;

    move-result-object v2

    check-cast v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;

    if-eqz v2, :cond_end_lp

    iget v2, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->side:I

    iget-object v3, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    invoke-virtual {v3, v2, v1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->showView(ILjava/util/List;)V

    const-string v0, "LivelyPort"

    const-string v1, "showView returned"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    goto :cond_end_lp

    :cond_list_null_lp
    const-string v0, "LivelyPort"

    const-string v1, "tapUp list=null"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    :cond_end_lp
    return-void
.end method'''

t = t[:i] + body + t[j:]
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('tapUp rewritten')
