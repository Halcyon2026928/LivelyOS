# -*- utf-8 -*-
"""把 flexwinInitLivelyFields 挪到真正被使用的 <init>()V，并加 entry 日志；同时删掉 <init>(Context) 里的死调用。"""
PATH = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"
CALL = "    invoke-direct {p0}, Lcom/android/server/wm/FloatHandleController;->flexwinInitLivelyFields()V"

FIELDS_NEW = """.method private flexwinInitLivelyFields()V
    .registers 4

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

    return-void
.end method"""

ENTRY = """    const-string v5, "FlexWin"

    const-string v6, "FloatHandleController.flexwinInitLively: entry"

    invoke-static {v5, v6}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I
"""


def main():
    lines = open(PATH, encoding="utf-8").read().split("\n")

    # 1) 删掉 <init>(Context) 里的死调用
    removed = 0
    i = 0
    while i < len(lines):
        if lines[i] == CALL:
            # 判断是否位于 <init>(Landroid/content/Context;)V 方法内
            j = i
            while j > 0 and not lines[j].startswith(".method"):
                j -= 1
            if "<init>(Landroid/content/Context;)V" in lines[j]:
                del lines[i]
                removed += 1
                continue
        i += 1
    print("removed dead call in <init>(Context):", removed)

    # 2) 替换 fields 方法体
    start = next(k for k, l in enumerate(lines) if l.startswith(".method private flexwinInitLivelyFields()V"))
    end = start
    while lines[end].strip() != ".end method":
        end += 1
    lines[start : end + 1] = FIELDS_NEW.split("\n")

    # 3) 在 <init>()V 的 return-void 前插入调用
    mstart = next(k for k, l in enumerate(lines) if l.startswith(".method public constructor <init>()V"))
    mend = mstart
    while lines[mend].strip() != ".end method":
        mend += 1
    lastret = max(k for k in range(mstart, mend) if lines[k].strip() == "return-void")
    lines[lastret:lastret] = ["", CALL, ""]
    print("inserted into <init>()V before line", lastret + 1)

    # 4) flexwinInitLively 里加 entry 日志（放在 :try_start_fw 之后第一条）
    s = next(k for k, l in enumerate(lines) if l.startswith(".method private flexwinInitLively()V"))
    for k in range(s, s + 30):
        if lines[k].strip() == ":try_start_fw":
            lines[k + 1:k + 1] = ENTRY.split("\n")
            break

    open(PATH, "w", encoding="utf-8").write("\n".join(lines))
    print("total lines", len(lines))


if __name__ == "__main__":
    main()
