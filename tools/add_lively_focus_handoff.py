# -*- coding: utf-8 -*-
import io, sys

F = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"

raw = open(F, "rb").read()
crlf = raw.count(b"\r\n")
lf = raw.count(b"\n") - crlf
print("CRLF=%d LF-only=%d" % (crlf, lf))
nl = "\r\n" if crlf > lf else "\n"

txt = raw.decode("utf-8")
if nl == "\r\n":
    txt = txt.replace("\r\n", "\n")

anchor = """    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinLivelyDispatch(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    .line 336
"""
if txt.count(anchor) != 1:
    print("ANCHOR_MATCH=%d 中止" % txt.count(anchor))
    sys.exit(1)

block = """    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinLivelyDispatch(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    .line 364
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :cond_lively_focus

    .line 365
    iget v0, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v3, 0x1

    if-ne v0, v3, :cond_lively_focus

    .line 366
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v0, v0, Lcom/android/server/wm/ActivityTaskManagerService;->mRootWindowContainer:Lcom/android/server/wm/RootWindowContainer;

    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/RootWindowContainer;->anyTaskForId(II)Lcom/android/server/wm/Task;

    move-result-object v0

    .line 367
    .local v0, "task":Lcom/android/server/wm/Task;
    if-eqz v0, :cond_lively_focus_task

    .line 368
    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    invoke-direct {p0, v1, v0}, Lcom/android/server/wm/FloatHandleController;->updateFocusToNextApp(Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/Task;)V

    .line 370
    :cond_lively_focus_task
    .end local v0    # "task":Lcom/android/server/wm/Task;
    :cond_lively_focus
    .line 336
"""
txt = txt.replace(anchor, block, 1)

out = txt.replace("\n", nl).encode("utf-8")
open(F, "wb").write(out)
print("新增 %d 行 / 删除 0 行" % (block.count("\n") - anchor.count("\n")))