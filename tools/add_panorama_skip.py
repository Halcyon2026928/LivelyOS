# -*- coding: utf-8 -*-
p=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\PanoramaFoldAnimationExecutor.smali"
raw=open(p,'rb').read()
nl=b'\r\n' if b'\r\n' in raw else b'\n'
s=raw.decode('utf-8')
anchor=('.method private shouldSkipEarlyTaskChangeInfo(Lcom/android/server/wm/Task;Lcom/android/server/wm/PanoramaFoldAnimationController$PanoramaFoldAnimationState;)Z'+nl.decode()+'    .registers 8'+nl.decode())
assert s.count(anchor)==1, s.count(anchor)
block='''
    iget v0, p1, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v1

    invoke-virtual {v1, v0}, Lcom/android/server/wm/FloatHandleController;->isLively(I)Z

    move-result v0

    if-eqz v0, :cond_lively_skip

    const-string v0, "PanoramaFoldAnimationExecutor"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "calculateTaskChangeInfo ignore lively task:"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I

    const/4 v0, 0x1

    return v0

    :cond_lively_skip
'''.replace('\n', nl.decode())
idx=s.index(anchor)+len(anchor)
new=s[:idx]+block+s[idx:]
open(p,'w',encoding='utf-8',newline='').write(new)
print("PanoramaFoldAnimationExecutor.smali 新增 %d 行 / 删除 0 行  换行=%s"%(block.count(nl.decode()), 'CRLF' if nl==b'\r\n' else 'LF'))