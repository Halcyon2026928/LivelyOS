# -*- utf-8 -*-
"""给 flexwinFillSnapshot 加 type 探针日志，并把寄存器扩到 12。
   目的：确认“后台运行”路径是否真的把 type 置成 1。
"""
import io

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

old = """.method private static flexwinFillSnapshot(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 9

    :try_start_fs
"""
new = """.method private static flexwinFillSnapshot(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 12

    const-string v7, "LivelyPort"

    new-instance v8, Ljava/lang/StringBuilder;

    invoke-direct {v8}, Ljava/lang/StringBuilder;-><init>()V

    const-string v9, "addCard type="

    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v8

    iget v9, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v8

    const-string v9, " taskId="

    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v8

    iget v9, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v8

    invoke-virtual {v8}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v8

    invoke-static {v7, v8}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    :try_start_fs
"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(P, 'w', encoding='utf-8').write(s)
print('probe added')
