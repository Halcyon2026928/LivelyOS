$ErrorActionPreference = 'Stop'
$root = 'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm'
$fc = Join-Path $root 'FloatHandleController.smali'
$bak = "$fc.bak_bg"

Copy-Item -LiteralPath $bak -Destination $fc -Force

function Norm([string]$s) { return ($s -replace "`r`n", "`n") }

$raw = Norm (Get-Content -LiteralPath $fc -Raw)
$methodCount0 = ([regex]::Matches($raw, '(?m)^\.method ')).Count
$lineCount0 = ($raw -split "`n").Count

# ---------- A) 屏外预启动段（寄存器 v4-v6） ----------
$preAnchor = Norm @'
    .line 1176
    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    const/4 v12, 0x0

    invoke-static {v12, v0}, Lcom/android/server/wm/FlexibleWindowUtils;->setFlexibleTaskOptions(Landroid/app/ActivityOptions;Lcom/android/server/wm/FlexibleTaskInfo;)Landroid/app/ActivityOptions;
'@
$preBlock = Norm @'
    .line 1354
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v4

    invoke-virtual {v4}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v4

    if-eqz v4, :lvPre_done

    invoke-virtual {v2}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z

    move-result v4

    if-eqz v4, :lvPre_done

    iget-object v4, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getOriginLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    if-nez v5, :lvPre_hasOrigin

    iget-object v4, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    new-instance v6, Landroid/graphics/Rect;

    invoke-direct {v6, v5}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v4, v6}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V

    goto :lvPre_offset

    :lvPre_hasOrigin
    iget-object v4, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v4

    new-instance v6, Landroid/graphics/Rect;

    invoke-direct {v6, v5}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v4, v6}, Landroid/graphics/Rect;->set(Landroid/graphics/Rect;)V

    :lvPre_offset
    iget-object v4, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v4

    const/16 v5, 0xfa0

    const/4 v6, 0x0

    invoke-virtual {v4, v5, v6}, Landroid/graphics/Rect;->offset(II)V

    invoke-virtual {p0, v2}, Lcom/android/server/wm/FloatHandleController;->processForPreLively(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :lvPre_done

'@
$cnt = ([regex]::Matches($raw, [regex]::Escape($preAnchor))).Count
if ($cnt -ne 1) { throw "anchorPre count=$cnt" }
$raw = $raw.Replace($preAnchor, ($preBlock + $preAnchor))

# ---------- B) moveTaskToFront 灵动分流 ----------
$liveAnchor = Norm @'
    :cond_148
    invoke-virtual {v11}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;
'@
$liveBlock = Norm @'
    :cond_148
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :lvA_skip

    iget v0, v11, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v0

    if-eqz v0, :lvA_notLively

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z

    move-result v1

    if-eqz v1, :lvA_notLively

    invoke-virtual {v11}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;

    move-result-object v1

    invoke-interface {v1}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;

    move-result-object v1

    check-cast v1, Lcom/android/server/wm/TaskExtImpl;

    invoke-virtual {v1}, Lcom/android/server/wm/TaskExtImpl;->getFlexibleCaptionView()Lcom/android/server/wm/FlexibleCaptionView;

    move-result-object v3

    if-eqz v3, :lvA_captionDone

    invoke-virtual {v1}, Lcom/android/server/wm/TaskExtImpl;->getFlexibleCaptionView()Lcom/android/server/wm/FlexibleCaptionView;

    move-result-object v3

    iget-object v3, v3, Lcom/android/server/wm/FlexibleCaptionView;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v3, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v3

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->getFlexibleTaskState()I

    move-result v6

    invoke-interface {v3, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setTaskState(I)V

    :lvA_captionDone
    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v3, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v3

    const/4 v6, 0x0

    invoke-interface {v3, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setExiting(Z)V

    const-string v3, "FloatHandleController"

    const-string/jumbo v6, "isSwitchToLively true "

    invoke-static {v3, v6}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I

    new-instance v6, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;

    invoke-direct {v6, p0, v0, v11}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;Lcom/android/server/wm/Task;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v4, 0x96

    invoke-virtual {v3, v6, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    new-instance v6, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;

    invoke-direct {v6, p0, v11}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v4, 0x3e8

    invoke-virtual {v3, v6, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void

    :lvA_notLively
    if-eqz v0, :lvA_skip

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v3, 0x6

    if-ne v1, v3, :lvA_chk1

    const-string v1, "FloatHandleController"

    const-string/jumbo v3, "skip remove FLOAT_TYPE_STATIC_TO_EXCHANGE"

    invoke-static {v1, v3}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :lvA_chk1
    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v3, 0x1

    if-ne v1, v3, :lvA_skip

    const-string v1, "FloatHandleController"

    const-string/jumbo v3, "skip remove FLOAT_TYPE_LIVELY"

    invoke-static {v1, v3}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :lvA_skip
    invoke-virtual {v11}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;
'@
$cnt = ([regex]::Matches($raw, [regex]::Escape($liveAnchor))).Count
if ($cnt -ne 1) { throw "anchorLive count=$cnt" }
$raw = $raw.Replace($liveAnchor, $liveBlock)

# ---------- C) 方法尾 pending ----------
$pendAnchor = Norm @'
    :cond_1ee
    move-object v11, p2

    .line 1887
    .end local p2    # "task":Lcom/android/server/wm/Task;
    .restart local v11    # "task":Lcom/android/server/wm/Task;
    :goto_1ef
    return-void
'@
$pendBlock = Norm @'
    :cond_1ee
    move-object v11, p2

    .line 1887
    .end local p2    # "task":Lcom/android/server/wm/Task;
    .restart local v11    # "task":Lcom/android/server/wm/Task;
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :lvB_skip

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    if-eqz v0, :lvB_skip

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    iget v3, v11, Lcom/android/server/wm/Task;->mTaskId:I

    if-ne v1, v3, :lvB_skip

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v3, 0x2

    if-ne v1, v3, :lvB_noType2

    const/4 v1, 0x1

    iput v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    :lvB_noType2
    invoke-virtual {v11}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;

    move-result-object v1

    invoke-interface {v1}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;

    move-result-object v1

    check-cast v1, Lcom/android/server/wm/TaskExtImpl;

    invoke-virtual {v1}, Lcom/android/server/wm/TaskExtImpl;->getFlexibleCaptionView()Lcom/android/server/wm/FlexibleCaptionView;

    move-result-object v3

    if-eqz v3, :lvB_captionDone

    invoke-virtual {v1}, Lcom/android/server/wm/TaskExtImpl;->getFlexibleCaptionView()Lcom/android/server/wm/FlexibleCaptionView;

    move-result-object v3

    iget-object v3, v3, Lcom/android/server/wm/FlexibleCaptionView;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v3, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v3

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->getFlexibleTaskState()I

    move-result v6

    invoke-interface {v3, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setTaskState(I)V

    :lvB_captionDone
    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v3, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v3

    const/4 v6, 0x0

    invoke-interface {v3, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setExiting(Z)V

    const/4 v1, 0x0

    iput-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    new-instance v1, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;

    invoke-direct {v1, p0, v0}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v4, 0x96

    invoke-virtual {v3, v1, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    new-instance v1, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;

    invoke-direct {v1, p0, v11}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v4, 0x3e8

    invoke-virtual {v3, v1, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    :lvB_skip
    :goto_1ef
    return-void
'@
$cnt = ([regex]::Matches($raw, [regex]::Escape($pendAnchor))).Count
if ($cnt -ne 1) { throw "anchorPend count=$cnt" }
$raw = $raw.Replace($pendAnchor, $pendBlock)

# ---------- D) lambda 25-28 public ----------
foreach ($n in 25,26,27,28) {
    $a = ".method private synthetic lambda`$moveTaskToFront`$$n("
    $b = ".method public synthetic lambda`$moveTaskToFront`$$n("
    $c = ([regex]::Matches($raw, [regex]::Escape($a))).Count
    if ($c -ne 1) { throw "lambda$n count=$c" }
    $raw = $raw.Replace($a, $b)
}

# ---------- 校验 ----------
$methodCount1 = ([regex]::Matches($raw, '(?m)^\.method ')).Count
$lineCount1 = ($raw -split "`n").Count
"methods: $methodCount0 -> $methodCount1"
"lines  : $lineCount0 -> $lineCount1 (added $($lineCount1-$lineCount0))"
if ($methodCount1 -ne $methodCount0) { throw 'method count changed, abort' }

[System.IO.File]::WriteAllText($fc, ($raw -replace "`n", "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
"patched ok: $fc"