$ErrorActionPreference = 'Stop'
$f = 'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali'
$raw = [IO.File]::ReadAllText($f)
$raw = $raw -replace "`r`n", "`n"
$lines = $raw -split "`n"

# ---------- 预检锚点唯一性 ----------
$anchorA = "    invoke-static {}, Lcom/android/server/wm/WindowManagerService;->traceAfterWmsUnlock()V`n`n    .line 1176"
$cntA = ([regex]::Matches($raw, [regex]::Escape($anchorA))).Count
$cntB = ([regex]::Matches($raw, "(?m)^    :cond_1ce`$")).Count
$cntC = ([regex]::Matches($raw, "(?m)^    :cond_1ee`$")).Count
"锚点A=$cntA  B=$cntB  C=$cntC"
if ($cntA -ne 1 -or $cntB -ne 1 -or $cntC -ne 1) { throw '锚点不唯一，终止' }

$blockA = @'
    .line 1175
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v4

    invoke-virtual {v4}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v4

    if-eqz v4, :cond_pl_end

    invoke-virtual {v2}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z

    move-result v4

    if-eqz v4, :cond_pl_end

    iget-object v4, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getOriginLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    if-nez v5, :cond_pl_has_origin

    new-instance v6, Landroid/graphics/Rect;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    invoke-direct {v6, v5}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v4, v6}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V

    goto :cond_pl_offset

    :cond_pl_has_origin
    new-instance v6, Landroid/graphics/Rect;

    invoke-direct {v6, v5}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    invoke-virtual {v5, v6}, Landroid/graphics/Rect;->set(Landroid/graphics/Rect;)V

    :cond_pl_offset
    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v5

    const/16 v6, 0xfa0

    const/4 v7, 0x0

    invoke-virtual {v5, v6, v7}, Landroid/graphics/Rect;->offset(II)V

    invoke-virtual {v1, v2}, Lcom/android/server/wm/FloatHandleController;->processForPreLively(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_pl_end
'@

$blockB = @'
    .line 1883
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v3

    invoke-virtual {v3}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v3

    if-eqz v3, :cond_lively_skip

    iget v3, v11, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->getFloatHandleInfo(I)Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-result-object v3

    if-eqz v3, :cond_lively_skip

    invoke-virtual {v3}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z

    move-result v4

    if-nez v4, :cond_lively_to_card

    iget v4, v3, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v5, 0x6

    if-eq v4, v5, :cond_lively_ret

    const/4 v5, 0x1

    if-eq v4, v5, :cond_lively_ret

    goto :cond_lively_skip

    :cond_lively_ret
    goto/16 :goto_1ef

    :cond_lively_to_card
    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v4, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v5

    invoke-virtual {v3}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->getFlexibleTaskState()I

    move-result v6

    invoke-interface {v5, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setTaskState(I)V

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v4, v11}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v5

    const/4 v6, 0x0

    invoke-interface {v5, v6}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setExiting(Z)V

    const-string v4, "FloatHandleController"

    const-string v5, "isSwitchToLively true "

    invoke-static {v4, v5}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I

    new-instance v4, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;

    invoke-direct {v4, p0, v3, v11}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;Lcom/android/server/wm/Task;)V

    iget-object v5, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v5, v5, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v6, 0x96

    invoke-virtual {v5, v4, v6, v7}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    new-instance v4, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;

    invoke-direct {v4, p0, v11}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V

    iget-object v5, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v5, v5, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v6, 0x3e8

    invoke-virtual {v5, v4, v6, v7}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    goto/16 :goto_1ef

    :cond_lively_skip
'@

$blockC = @'
    if-nez p2, :cond_pending_end

    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :cond_pending_end

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    if-eqz v0, :cond_pending_end

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    iget v2, p2, Lcom/android/server/wm/Task;->mTaskId:I

    if-eq v1, v2, :cond_pending_end

    iget v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v2, 0x2

    if-ne v1, v2, :cond_pending_state

    const/4 v1, 0x1

    iput v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    :cond_pending_state
    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v1, p2}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v1

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->getFlexibleTaskState()I

    move-result v2

    invoke-interface {v1, v2}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setTaskState(I)V

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mFlexibleTaskController:Lcom/android/server/wm/FlexibleTaskController;

    invoke-virtual {v1, p2}, Lcom/android/server/wm/FlexibleTaskController;->getFlexibleInfoManager(Lcom/android/server/wm/Task;)Lcom/android/server/wm/IOplusFlexibleInfoManager;

    move-result-object v1

    const/4 v2, 0x0

    invoke-interface {v1, v2}, Lcom/android/server/wm/IOplusFlexibleInfoManager;->setExiting(Z)V

    const/4 v1, 0x0

    iput-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    new-instance v1, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;

    invoke-direct {v1, p0, v0}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v2, v2, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v3, 0x96

    invoke-virtual {v2, v1, v3, v4}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    new-instance v1, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;

    invoke-direct {v1, p0, p2}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v2, v2, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    const-wide/16 v3, 0x3e8

    invoke-virtual {v2, v1, v3, v4}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    :cond_pending_end
'@

$blockA = ($blockA -replace "`r`n", "`n").TrimEnd("`n")
$blockB = ($blockB -replace "`r`n", "`n").TrimEnd("`n")
$blockC = ($blockC -replace "`r`n", "`n").TrimEnd("`n")

# ---------- 重写：按行拼接 ----------
$out = New-Object System.Collections.Generic.List[string]
for ($i = 0; $i -lt $lines.Count; $i++) {
    $ln = $lines[$i]
    if ($ln -eq '    :cond_1ce') {
        $out.Add($blockB)
        $out.Add('')
    }
    if ($ln -eq '    :cond_1ee') {
        $out.Add($ln)
        $out.Add('')
        $out.Add($blockC)
        $out.Add('')
        continue
    }
    if ($ln -eq '    invoke-static {}, Lcom/android/server/wm/WindowManagerService;->traceAfterWmsUnlock()V' -and $lines[$i + 1] -eq '' -and $lines[$i + 2] -eq '    .line 1176') {
        $out.Add($ln)
        $out.Add('')
        $out.Add($blockA)
        $i += 1
        continue
    }
    $out.Add($ln)
}

$newRaw = ($out -join "`n")
# lambda 可见性放开
foreach ($n in 25, 26, 27, 28) {
    $newRaw = $newRaw.Replace(".method private synthetic lambda`$moveTaskToFront`$$n(", ".method public synthetic lambda`$moveTaskToFront`$$n(")
}
[IO.File]::WriteAllText($f, $newRaw, (New-Object System.Text.UTF8Encoding($false)))

$chk = [IO.File]::ReadAllText($f)
"新行数: " + ($chk -split "`n").Count
"method数: " + ([regex]::Matches($chk, '(?m)^\.method ')).Count
"moveToBack: " + ([regex]::Matches($chk, 'moveToBack')).Count
"0xfa0: " + ([regex]::Matches($chk, '0xfa0')).Count
"Lambda34 实例化: " + ([regex]::Matches($chk, 'new-instance v4, Lcom/android/server/wm/FloatHandleController\$\$ExternalSyntheticLambda34')).Count
"public synthetic lambda: " + ([regex]::Matches($chk, '\.method public synthetic lambda\$moveTaskToFront\$')).Count
"CR异常: " + ([regex]::Matches($chk, "(?<!`r)`n")).Count