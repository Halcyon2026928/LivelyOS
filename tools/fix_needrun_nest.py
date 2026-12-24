# -*- utf-8 -*-
"""把 mNeedRun -> type=1 块从 mFloatRecoverUseUserPos 嵌套里提出来。"""
import io

P = r'work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'
s = io.open(P, encoding='utf-8').read()

if ':cond_lively_check' in s:
    print('already patched')
    raise SystemExit

# 1) 外层 mFloatRecoverUseUserPos 的跳转不再直接回 return，而是落到 lively 判断
a_old = """    .line 519
    iget-boolean v4, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mFloatRecoverUseUserPos:Z

    if-eqz v4, :cond_16b
"""
a_new = """    .line 519
    iget-boolean v4, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mFloatRecoverUseUserPos:Z

    if-eqz v4, :cond_lively_check
"""
assert s.count(a_old) == 1, ('A', s.count(a_old))
s = s.replace(a_old, a_new)

# 2) instance-of 失败的跳转同样落到 lively 判断
b_old = """    instance-of v6, v4, Lcom/android/server/wm/OplusFlexibleInfoManager;

    if-eqz v6, :cond_16b
"""
b_new = """    instance-of v6, v4, Lcom/android/server/wm/OplusFlexibleInfoManager;

    if-eqz v6, :cond_lively_check
"""
assert s.count(b_old) == 1, ('B', s.count(b_old))
s = s.replace(b_old, b_new)

# 3) 在 .line 526 前插入标签
c_old = """    .line 526
    iget-boolean v13, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z
"""
c_new = """    :cond_lively_check
    .line 526
    iget-boolean v13, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z
"""
assert s.count(c_old) == 1, ('C', s.count(c_old))
s = s.replace(c_old, c_new)

io.open(P, 'w', encoding='utf-8').write(s)
print('patched: lively check de-nested')
