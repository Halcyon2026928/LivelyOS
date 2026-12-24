# -*- coding: utf-8 -*-
# 修 tapUp 里 size 守卫反向：if-nez -> if-eqz（size==0 才返回）
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()
i = t.index('.method public onFloatHandleViewSingleTapUp()V')
j = t.index('.end method', i)

body = t[i:j]
old = '''    if-nez v2, :cond_end_lp

    const/4 v2, 0x0

    invoke-interface {v1, v2}, Ljava/util/List;->get(I)Ljava/lang/Object;'''
assert body.count(old) == 1, body.count(old)
new = '''    if-eqz v2, :cond_end_lp

    const/4 v2, 0x0

    invoke-interface {v1, v2}, Ljava/util/List;->get(I)Ljava/lang/Object;'''
body = body.replace(old, new)
t = t[:i] + body + t[j:]
io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('tapUp guard fixed')
