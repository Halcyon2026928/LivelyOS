# -*- utf-8 -*-
"""按官方 updateInfoMapForAdd 修正两处被写反的分支条件。"""
import io

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

# 1) 官方：if (livelySize == 2) changeToStatic(...)；原实现写成了 !=2 才降级
a_old = """    const/4 v3, 0x2

    if-eq v1, v3, :cond_lm_insert0
"""
a_new = """    const/4 v3, 0x2

    if-ne v1, v3, :cond_lm_insert0
"""
assert s.count(a_old) == 1, ('A', s.count(a_old))
s = s.replace(a_old, a_new)

# 2) 官方：if (size == LIMIT_FLOAT_NUM) remove(size-1)；原实现写成了 < limit 才移除
b_old = """    invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->getLimitMaxFloatNum()I

    move-result v3

    if-ge v2, v3, :cond_lm_add
"""
b_new = """    invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->getLimitMaxFloatNum()I

    move-result v3

    if-ne v2, v3, :cond_lm_add
"""
assert s.count(b_old) == 1, ('B', s.count(b_old))
s = s.replace(b_old, b_new)

io.open(P, 'w', encoding='utf-8').write(s)
print('patched: updateInfoMapForAdd order fixed')
