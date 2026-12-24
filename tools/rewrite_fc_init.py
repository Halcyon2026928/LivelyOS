# -*- utf-8 -*-
"""重写 flexwinInitLively 为 verifier 友好形态（避免不同分支在合流点产生寄存器类型冲突）。"""
import re

PATH = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"

NEW = """.method private flexwinInitLively()V
    .registers 8

    :try_start_fw
    const/4 v0, 0x0

    const/4 v2, 0x0

    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v2

    if-eqz v2, :fw_chk

    invoke-virtual {v2}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    :fw_chk
    if-eqz v0, :fw_ret

    new-instance v3, Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    invoke-direct {v3, v4}, Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;-><init>(Landroid/content/Context;)V

    iput-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewFpsPolicy:Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewMemoryCpuPolicy:Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewFpsPolicy:Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;->getInstance()Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;

    move-result-object v3

    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    if-nez v4, :fw_log

    new-instance v3, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    iget-object v5, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v5, v5, Lcom/android/server/wm/ActivityTaskManagerService;->mWindowManager:Lcom/android/server/wm/WindowManagerService;

    invoke-direct {v3, v4, v5}, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;-><init>(Landroid/content/Context;Lcom/android/server/wm/WindowManagerService;)V

    iput-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyNotificationHelper:Lcom/android/server/wm/floathandle/LivelyNotificationHelper;

    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    :fw_log
    const-string v5, "FlexWin"

    const-string v6, "FloatHandleController.flexwinInitLively: bootstrap done"

    invoke-static {v5, v6}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    :fw_ret
    :try_end_fw
    .catch Ljava/lang/Throwable; {:try_start_fw .. :try_end_fw} :catch_fw

    return-void

    :catch_fw
    move-exception v0

    const-string v5, "FlexWin"

    new-instance v6, Ljava/lang/StringBuilder;

    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V

    const-string v5, "FloatHandleController.flexwinInitLively: ERROR "

    invoke-virtual {v6, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v6, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v6

    const-string v5, "FlexWin"

    invoke-static {v5, v6}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method"""


def main():
    lines = open(PATH, encoding="utf-8").read().split("\n")
    start = None
    for i, l in enumerate(lines):
        if l.startswith(".method private flexwinInitLively()V"):
            start = i
            break
    if start is None:
        raise SystemExit("method not found")
    end = start
    while lines[end].strip() != ".end method":
        end += 1
    lines[start : end + 1] = NEW.split("\n")
    open(PATH, "w", encoding="utf-8").write("\n".join(lines))
    print("rewritten lines %d..%d -> new total %d" % (start, end, len(lines)))


if __name__ == "__main__":
    main()
