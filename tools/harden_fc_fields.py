# -*- utf-8 -*-
"""给 flexwinInitLivelyFields 加 try/catch Throwable 保护，避免构造器抛异常拖死 system_server。"""
PATH = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"

NEW = """.method private flexwinInitLivelyFields()V
    .registers 4

    :try_start_ff
    const-string v0, "FlexWin"

    const-string v1, "FloatHandleController.flexwinInitLivelyFields: entry"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    new-instance v0, Ljava/util/concurrent/ConcurrentHashMap;

    invoke-direct {v0}, Ljava/util/concurrent/ConcurrentHashMap;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyOpenRect:Ljava/util/concurrent/ConcurrentHashMap;

    const/4 v0, 0x0

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyStateChangeListeners:Ljava/util/ArrayList;

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    invoke-direct {v0}, Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewMemoryCpuPolicy:Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    const-string v0, "FlexWin"

    const-string v1, "FloatHandleController.flexwinInitLivelyFields: done"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    :try_end_ff
    return-void

    :catch_ff
    move-exception v2

    const-string v0, "FlexWin"

    const-string v1, "FloatHandleController.flexwinInitLivelyFields: ERROR "

    invoke-virtual {v1}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v2}, Ljava/lang/Throwable;->getMessage()Ljava/lang/String;

    move-result-object v2

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method"""


def main():
    lines = open(PATH, encoding="utf-8").read().split("\n")
    start = next(k for k, l in enumerate(lines) if l.startswith(".method private flexwinInitLivelyFields()V"))
    end = start
    while lines[end].strip() != ".end method":
        end += 1
    lines[start : end + 1] = NEW.split("\n")
    open(PATH, "w", encoding="utf-8").write("\n".join(lines))
    print("rewrote fields method, total lines", len(lines))


if __name__ == "__main__":
    main()
