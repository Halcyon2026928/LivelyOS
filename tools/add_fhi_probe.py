# -*- utf-8 -*-
"""在 getFloatHandleInfo 出口打印最终 type，定位 mNeedRun 段是否生效。"""
import io

P = r'work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'
s = io.open(P, encoding='utf-8').read()

old = """    :cond_16b
    return-object v5
"""
new = """    :cond_16b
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
assert s.count(old) == 1
s = s.replace(old, new)
io.open(P, 'w', encoding='utf-8').write(s)
print('fhi probe inserted')
