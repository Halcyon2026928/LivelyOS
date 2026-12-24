# -*- utf-8 -*-
"""回撤球显隐自创补丁，恢复原状。"""
import io

P = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
s = io.open(P, encoding='utf-8').read()

a_new = """    invoke-virtual {v3, v2, v1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->showView(ILjava/util/List;)V

    const/16 v2, 0x8

    invoke-virtual {p0, v2}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->setViewVisible(I)V

    const-string v0, "LivelyPort"

    const-string v1, "LivelyPort: hide ball"
"""
a_old = """    invoke-virtual {v3, v2, v1}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->showView(ILjava/util/List;)V

    const-string v0, "LivelyPort"

    const-string v1, "showView returned"
"""
assert s.count(a_new) == 1, ('A', s.count(a_new))
s = s.replace(a_new, a_old)

b_new = """.method public hideLivelyPanel()V
    .registers 2

    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->hideView()V

    :cond_end
    const/4 v0, 0x0

    invoke-virtual {p0, v0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->setViewVisible(I)V

    return-void
"""
b_old = """.method public hideLivelyPanel()V

    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V

    .registers 1

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->hideView()V

    :cond_end
    return-void
"""
assert s.count(b_new) == 1, ('B', s.count(b_new))
s = s.replace(b_new, b_old)

io.open(P, 'w', encoding='utf-8').write(s)
print('reverted ball visibility patch')
