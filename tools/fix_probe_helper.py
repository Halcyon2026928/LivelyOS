# -*- utf-8 -*-
"""把 helper 改为只接 FloatHandleInfo（v5 ≤ v15，invoke 35c 合法）。"""
import io

P = r'work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'
t = io.open(P, encoding='utf-8').read()

# 替换调用
t = t.replace(
    "    invoke-static {p0, v5}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->flexwinLogInfo(Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V",
    "    invoke-static {v5}, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->flexwinLogInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V"
)

# 整体替换 helper 方法
start = t.find(".method private static flexwinLogInfo(")
assert start > -1
end = t.find(".end method", start) + len(".end method")
new_helper = """.method private static flexwinLogInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 4

    const-string v0, "LivelyPort"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "fhi type="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    iget v2, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method"""
t = t[:start] + new_helper + t[end:]
io.open(P, 'w', encoding='utf-8').write(t)
print('helper rewritten')
