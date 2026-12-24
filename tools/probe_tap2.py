# -*- coding: utf-8 -*-
# 只加日志探针（第二版）：ensureLively 结果 + showView 入口
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()
assert 'LivelyPort' not in t

head = '.method private ensureLively()V'
i = t.index(head)
j = t.index('.end method', i)
body = t[i:j]
old = '''    :cond_end
    return-void
'''
assert body.count(old) == 1
new = '''    :cond_end
    const-string v1, "LivelyPort"

    const-string v2, "ensureLively done"

    invoke-static {v1, v2}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
'''
body = body.replace(old, new)
t = t[:i] + body + t[j:]

old2 = '''    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;'''
assert t.count(old2) == 1
new2 = '''    const-string v0, "LivelyPort"

    const-string v1, "tapUp enter"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mController:Lcom/android/server/wm/FloatHandleController;'''
t = t.replace(old2, new2)
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('probes ok')
