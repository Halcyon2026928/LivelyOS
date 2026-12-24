# -*- utf-8 -*-
"""在 2006 分支加两条判定探针：case 是否命中 / setNeedRun 取值。"""
import io

P = r'work\c17_smali3\com\android\server\wm\FlexibleTaskController.smali'
s = io.open(P, encoding='utf-8').read()

old = """    :sswitch_lively
    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;
"""
new = """    :sswitch_lively
    const-string v0, "LivelyPort"

    const-string v1, "livelyCase hit"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;
"""
assert s.count(old) == 1
s = s.replace(old, new)

old2 = """    invoke-virtual {v10, v15}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->setNeedRun(Z)V

    const/4 v12, 0x2
"""
new2 = """    invoke-virtual {v10, v15}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->setNeedRun(Z)V

    if-eqz v15, :lively_nr_false

    const-string v0, "LivelyPort"

    const-string v1, "livelyCase needRun=true"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    goto :lively_nr_done

    :lively_nr_false
    const-string v0, "LivelyPort"

    const-string v1, "livelyCase needRun=false"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    :lively_nr_done
    const/4 v12, 0x2
"""
assert s.count(old2) == 1
s = s.replace(old2, new2)

io.open(P, 'w', encoding='utf-8').write(s)
print('probe inserted')
