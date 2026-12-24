$ErrorActionPreference = 'Stop'
$fc = 'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali'
$raw = (Get-Content -LiteralPath $fc -Raw) -replace "`r`n", "`n"

$oldHeader = @'
.method public startActivityByFloatInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;Ljava/lang/String;)V
    .registers 25
'@
$newHeader = @'
.method public startActivityByFloatInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;Ljava/lang/String;)V
    .registers 22
'@
$oldHeader = $oldHeader -replace "`r`n", "`n"
$newHeader = $newHeader -replace "`r`n", "`n"
if (-not $raw.Contains($oldHeader)) { throw 'header25 not found' }
$raw = $raw.Replace($oldHeader, $newHeader)

$startMark = "    .line 1354`n"
$endMark = "    :lvPre_done`n"
$s = $raw.IndexOf($startMark)
if ($s -lt 0) { throw 'pre block start not found' }
$e = $raw.IndexOf($endMark, $s)
if ($e -lt 0) { throw 'pre block end not found' }
$e = $e + $endMark.Length

$newBlock = @'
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
$newBlock = $newBlock -replace "`r`n", "`n"

$raw = $raw.Substring(0, $s) + $newBlock + $raw.Substring($e)
[System.IO.File]::WriteAllText($fc, ($raw -replace "`n", "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
'ok'