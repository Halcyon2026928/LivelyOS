# -*- utf-8 -*-
"""照官方 realmeUI7：Lively 支持时卡片上限 12（LIMIT_FLOAT_NUM/DEFAULT = 12，
mLimitMaxFloatNum 取 LIMIT_FLOAT_NUM，loadResource 取 DEFAULT_LIMIT_FLOAT_NUM）。"""
import io

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

# 1/2 字段值
f1_old = '.field public static final LIMIT_FLOAT_NUM:I = 0x2\n'
f1_new = '.field public static final LIMIT_FLOAT_NUM:I = 0xc\n'
f2_old = '.field public static final DEFAULT_LIMIT_FLOAT_NUM:I = 0x2\n'
f2_new = '.field public static final DEFAULT_LIMIT_FLOAT_NUM:I = 0xc\n'
assert s.count(f1_old) == 1, ('LIMIT field', s.count(f1_old))
assert s.count(f2_old) == 1, ('DEFAULT field', s.count(f2_old))
s = s.replace(f1_old, f1_new).replace(f2_old, f2_new)

# 3/4 两处构造器：mLimitMaxFloatNum = LIMIT_FLOAT_NUM（官方 132 行）
c_old = """    .line 135
    const/4 v0, 0x2

    iput v0, p0, Lcom/android/server/wm/FloatHandleController;->mLimitMaxFloatNum:I
"""
c_new = """    .line 135
    sget v0, Lcom/android/server/wm/FloatHandleController;->LIMIT_FLOAT_NUM:I

    iput v0, p0, Lcom/android/server/wm/FloatHandleController;->mLimitMaxFloatNum:I
"""
assert s.count(c_old) == 2, ('ctor', s.count(c_old))
s = s.replace(c_old, c_new)

# 5 loadResource：默认取 DEFAULT_LIMIT_FLOAT_NUM（官方 1736 行）
r_old = """    const/4 v1, 0x2

    if-eqz v0, :cond_16
"""
r_new = """    sget v1, Lcom/android/server/wm/FloatHandleController;->DEFAULT_LIMIT_FLOAT_NUM:I

    if-eqz v0, :cond_16
"""
assert s.count(r_old) == 1, ('loadResource', s.count(r_old))
s = s.replace(r_old, r_new)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patched: fields 2, ctors 2, loadResource 1')
