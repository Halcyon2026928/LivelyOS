# -*- coding: utf-8 -*-
# 只加日志探针：确认点击悬浮球实际走进了哪条分支、面板是否建成
import io

FV = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleView.smali'
WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'

for p in (FV, WM):
    t = io.open(p, encoding='utf-8').read()
    assert 'LivelyPort' not in t, 'already probed: ' + p

TAG = 'const-string v7, "LivelyPort"'

# 1) FloatHandleView: 进 lively 分支
t = io.open(FV, encoding='utf-8').read()
old = ':cond_lively_tap\n    const/4 v4, 0x1\n'
assert t.count(old) == 1
new = (':cond_lively_tap\n'
       '    const-string v7, "LivelyPort"\n\n'
       '    const-string v8, "tap -> lively branch"\n\n'
       '    invoke-static {v7, v8}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n\n'
       '    const/4 v4, 0x1\n')
t = t.replace(old, new)
io.open(FV, 'w', encoding='utf-8', newline='\n').write(t)

# 2) Manager: ensureLively 结果 + showView 入参
t = io.open(WM, encoding='utf-8').read()
old = '''    :cond_end
    return-void
.end method

.method public onFloatHandleViewSingleTapUp()V'''
assert t.count(old) == 1, 'ensure tail anchor'
new = '''    :cond_end
    const-string v1, "LivelyPort"

    const-string v2, "ensureLively done"

    invoke-static {v1, v2}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method

.method public onFloatHandleViewSingleTapUp()V'''
t = t.replace(old, new)

old2 = '''    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;'''
assert t.count(old2) == 1, 'tapup anchor'
new2 = '''    const-string v0, "LivelyPort"

    const-string v1, "onFloatHandleViewSingleTapUp enter"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;'''
t = t.replace(old2, new2)
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('probes added')
