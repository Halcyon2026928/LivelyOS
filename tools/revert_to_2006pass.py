# -*- utf-8 -*-
"""把源码回撤到「实时画面2006透传」那一版：撤销 type 嵌套修复、删掉 tapCtx 探针。"""
import io

# 1) ExitFlexibleTaskToFloatStrategy：恢复原来的两条 :cond_16b 跳转并删掉新标签
P1 = r'work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'
s = io.open(P1, encoding='utf-8').read()

if ':cond_lively_check' in s:
    a_new = """    if-eqz v4, :cond_lively_check
"""
    a_old = """    if-eqz v4, :cond_16b
"""
    assert s.count(a_new) == 1, ('A', s.count(a_new))
    s = s.replace(a_new, a_old)

    b_new = """    if-eqz v6, :cond_lively_check
"""
    b_old = """    if-eqz v6, :cond_16b
"""
    assert s.count(b_new) == 1, ('B', s.count(b_new))
    s = s.replace(b_new, b_old)

    c_new = """    :cond_lively_check
    .line 526
"""
    c_old = """    .line 526
"""
    assert s.count(c_new) == 1, ('C', s.count(c_new))
    s = s.replace(c_new, c_old)
    io.open(P1, 'w', encoding='utf-8').write(s)
    print('reverted: needrun de-nest')
else:
    print('skip: needrun already original')

# 2) FloatHandleView：删除 tapCtx 探针
P2 = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali'
t = io.open(P2, encoding='utf-8').read()
start = t.find('    const-string v9, "LivelyPort"')
if start != -1 and 'tapCtx size=' in t:
    end_marker = '    invoke-static {v9, v10}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n\n'
    end = t.find(end_marker, start)
    assert end != -1
    end += len(end_marker)
    t = t[:start] + t[end:]
    io.open(P2, 'w', encoding='utf-8').write(t)
    print('reverted: tapCtx probe removed')
else:
    print('skip: tapCtx probe not present')
