# -*- utf-8 -*-
"""撤销 fix_limit12.py：5 处改动全部回到 C17 原版。"""
import io

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

f1_new = '.field public static final LIMIT_FLOAT_NUM:I = 0xc\n'
f1_old = '.field public static final LIMIT_FLOAT_NUM:I = 0x2\n'
f2_new = '.field public static final DEFAULT_LIMIT_FLOAT_NUM:I = 0xc\n'
f2_old = '.field public static final DEFAULT_LIMIT_FLOAT_NUM:I = 0x2\n'
assert s.count(f1_new) == 1, ('LIMIT', s.count(f1_new))
assert s.count(f2_new) == 1, ('DEFAULT', s.count(f2_new))
s = s.replace(f1_new, f1_old).replace(f2_new, f2_old)

c_new = """    .line 135
    sget v0, Lcom/android/server/wm/FloatHandleController;->LIMIT_FLOAT_NUM:I

    iput v0, p0, Lcom/android/server/wm/FloatHandleController;->mLimitMaxFloatNum:I
"""
c_old = """    .line 135
    const/4 v0, 0x2

    iput v0, p0, Lcom/android/server/wm/FloatHandleController;->mLimitMaxFloatNum:I
"""
assert s.count(c_new) == 2, ('ctor', s.count(c_new))
s = s.replace(c_new, c_old)

r_new = """    sget v1, Lcom/android/server/wm/FloatHandleController;->DEFAULT_LIMIT_FLOAT_NUM:I

    if-eqz v0, :cond_16
"""
r_old = """    const/4 v1, 0x2

    if-eqz v0, :cond_16
"""
assert s.count(r_new) == 1, ('loadResource', s.count(r_new))
s = s.replace(r_new, r_old)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('reverted: fields 2, ctors 2, loadResource 1')
