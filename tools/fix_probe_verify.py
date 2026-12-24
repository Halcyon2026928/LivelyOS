# -*- utf-8 -*-
"""撤销导致 VerifyError 的 v0/v1 探针，改用类型安全的对象传参探针。"""
import io, re

# 1) FlexibleTaskController：整块删除 +30 探针
P1 = r'work\c17_smali3\com\android\server\wm\FlexibleTaskController.smali'
s = io.open(P1, encoding='utf-8').read()

blk1 = """    :sswitch_lively
    const-string v0, "LivelyPort"

    const-string v1, "livelyCase hit"

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

"""
s = s.replace(blk1, "    :sswitch_lively\n")

blk2 = """    invoke-virtual {v10, v15}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->setNeedRun(Z)V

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
blk2_ok = """    invoke-virtual {v10, v15}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->setNeedRun(Z)V

    const/4 v12, 0x2
"""
assert s.count(blk2) == 1, s.count(blk2)
s = s.replace(blk2, blk2_ok)
io.open(P1, 'w', encoding='utf-8').write(s)
print('FlexibleTaskController reverted')

# 2) ExitFlexibleTaskToFloatStrategy：删掉 v1/v2/v3 探针，改为对象传参
P2 = r'work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'
t = io.open(P2, encoding='utf-8').read()

old_fhi = """    :cond_16b
    const-string v1, "LivelyPort"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "fhi type="

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    iget v3, v5, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v1, v2}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-object v5
"""
new_fhi = """    :cond_16b
    invoke-static {p0, v5}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->flexwinLogInfo(Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    return-object v5
"""
assert t.count(old_fhi) == 1
t = t.replace(old_fhi, new_fhi)

if 'flexwinLogInfo(Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V\n' not in t.split('invoke-static')[0]:
    helper = """
.method private static flexwinLogInfo(Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 6

    const-string v0, "LivelyPort"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "fhi needRun="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    iget-boolean v2, p0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    const-string v2, " type="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    iget v2, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method
"""
    t = t.rstrip() + "\n" + helper

io.open(P2, 'w', encoding='utf-8').write(t)
print('ToFloat strategy probe made verifier-safe')
