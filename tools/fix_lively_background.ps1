$ErrorActionPreference = 'Stop'
$root = 'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm'
$fc = Join-Path $root 'FloatHandleController.smali'

Copy-Item -LiteralPath $fc -Destination "$fc.bak_bg" -Force

function Norm([string]$s) { return ($s -replace "`r`n", "`n") }

$raw = Norm (Get-Content -LiteralPath $fc -Raw)

# ---------- 1) startActivityByFloatInfo: .registers 22 -> 25 ----------
$hdrAnchor = Norm @'
.method public startActivityByFloatInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;Ljava/lang/String;)V
    .registers 22
'@
$hdrNew = Norm @'
.method public startActivityByFloatInfo(Lcom/android/server/wm/floathandle/FloatHandleInfo;Ljava/lang/String;)V
    .registers 25
'@
if (-not $raw.Contains($hdrAnchor)) { throw 'anchor1: startActivityByFloatInfo header not found' }
$raw = $raw.Replace($hdrAnchor, $hdrNew)

# ---------- 2) 屏外预启动段 ----------
$preAnchor = Norm @'
    .line 1176
    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;
'@
$preBlock = Norm @'
    .line 1354
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v19

    invoke-virtual {v19}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v19

    if-eqz v19, :lvPre_done

    invoke-virtual {v2}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z

    move-result v19

    if-eqz v19, :lvPre_done

    iget-object v19, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v19}, Lcom/android/server/wm/FlexibleTaskInfo;->getOriginLaunchBounds()Landroid/graphics/Rect;

    move-result-object v20

    if-nez v20, :lvPre_hasOrigin

    iget-object v19, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v19}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v20

    new-instance v21, Landroid/graphics/Rect;

    invoke-direct {v21, v20}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v19, v21}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V

    goto :lvPre_offset

    :lvPre_hasOrigin
    iget-object v19, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v19}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v19

    new-instance v21, Landroid/graphics/Rect;

    invoke-direct {v21, v20}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v19, v21}, Landroid/graphics/Rect;->set(Landroid/graphics/Rect;)V

    :lvPre_offset
    iget-object v19, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v19}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v19

    const/16 v20, 0xfa0

    const/4 v21, 0x0

    invoke-virtual {v19, v20, v21}, Landroid/graphics/Rect;->offset(II)V

    invoke-virtual {p0, v2}, Lcom/android/server/wm/FloatHandleController;->processForPreLively(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :lvPre_done

'@
if (-not $raw.Contains($preAnchor)) { throw 'anchor2: pre-lively insert point not found' }
$raw = $raw.Replace($preAnchor, ($preBlock + $preAnchor))

# ---------- 3) moveTaskToFront: 官方灵动分流 ----------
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
if (-not $raw.Contains($liveAnchor)) { throw 'anchor3: cond_148 not found' }
$raw = $raw.Replace($liveAnchor, $liveBlock)

# ---------- 4) 方法尾 pending 2->1 ----------
$pendAnchor = Norm @'
    .restart local v11    # "task":Lcom/android/server/wm/Task;
    :goto_1ef
    return-void
'@
$pendBlock = Norm @'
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
if (-not $raw.Contains($pendAnchor)) { throw 'anchor4: method tail not found' }
$raw = $raw.Replace($pendAnchor, $pendBlock)

# ---------- 5) lambda 25-28 -> public ----------
foreach ($n in 25,26,27,28) {
    $a = ".method private synthetic lambda`$moveTaskToFront`$$n("
    $b = ".method public synthetic lambda`$moveTaskToFront`$$n("
    if (-not $raw.Contains($a)) { throw "anchor5: lambda$n not found" }
    $raw = $raw.Replace($a, $b)
}

$out = $raw -replace "`n", "`r`n"
[System.IO.File]::WriteAllText($fc, $out, (New-Object System.Text.UTF8Encoding($false)))
"patched: $fc"

# ---------- 6) 四个 Runnable 胶水类 ----------
$lambda34 = @'
.class public final synthetic Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

.field public final synthetic f$2:Lcom/android/server/wm/Task;


# direct methods
.method public synthetic constructor <init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;Lcom/android/server/wm/Task;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iput-object p3, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$2:Lcom/android/server/wm/Task;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 4

    .line 0
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda34;->f$2:Lcom/android/server/wm/Task;

    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/FloatHandleController;->lambda$moveTaskToFront$25(Lcom/android/server/wm/floathandle/FloatHandleInfo;Lcom/android/server/wm/Task;)V

    return-void
.end method
'@

$lambda35 = @'
.class public final synthetic Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Lcom/android/server/wm/Task;


# direct methods
.method public synthetic constructor <init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;->f$1:Lcom/android/server/wm/Task;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 4

    .line 0
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda35;->f$1:Lcom/android/server/wm/Task;

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->lambda$moveTaskToFront$26(Lcom/android/server/wm/Task;)V

    return-void
.end method
'@

$lambda36 = @'
.class public final synthetic Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;


# direct methods
.method public synthetic constructor <init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 4

    .line 0
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda36;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->lambda$moveTaskToFront$27(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    return-void
.end method
'@

$lambda37 = @'
.class public final synthetic Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Lcom/android/server/wm/Task;


# direct methods
.method public synthetic constructor <init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;->f$1:Lcom/android/server/wm/Task;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 4

    .line 0
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda37;->f$1:Lcom/android/server/wm/Task;

    invoke-virtual {v0, v1}, Lcom/android/server/wm/FloatHandleController;->lambda$moveTaskToFront$28(Lcom/android/server/wm/Task;)V

    return-void
.end method
'@

$map = @{
  'FloatHandleController$$ExternalSyntheticLambda34.smali' = $lambda34
  'FloatHandleController$$ExternalSyntheticLambda35.smali' = $lambda35
  'FloatHandleController$$ExternalSyntheticLambda36.smali' = $lambda36
  'FloatHandleController$$ExternalSyntheticLambda37.smali' = $lambda37
}
foreach ($k in $map.Keys) {
    $p = Join-Path $root $k
    [System.IO.File]::WriteAllText($p, ($map[$k] -replace "`n", "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
    "written: $k"
}