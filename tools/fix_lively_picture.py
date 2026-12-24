# -*- utf-8 -*-
"""按官方 5200 FloatHandleController 补齐 lively 链路：
   1) addFloatHandle: takeTaskSnapshot -> info.snapShot
   2) addFloatHandle: type==1 -> dispatchLivelyStateChange(info,1)
   3) updateInfoMapForAdd: lively 分支（type==1 插 0、livelySize==2 降级、notify 通知）
   新增：3 个静态辅助方法 + 2 个 Runnable 内部类
"""
import io, os

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

OWNER = 'Lcom/android/server/wm/FloatHandleController;'
INFO = 'Lcom/android/server/wm/floathandle/FloatHandleInfo;'

if 'flexwinFillSnapshot' in s:
    print('already patched')
    raise SystemExit

# ---------- 1. addFloatHandle: 快照 + dispatch ----------
old = """    :cond_68
    invoke-direct {p0, p1}, Lcom/android/server/wm/FloatHandleController;->updateInfoMapForAdd(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
"""
new = """    :cond_68
    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinFillSnapshot(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-direct {p0, p1}, Lcom/android/server/wm/FloatHandleController;->updateInfoMapForAdd(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinLivelyDispatch(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)

# ---------- 2. updateInfoMapForAdd: lively 分支 ----------
old2 = """.method private updateInfoMapForAdd(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 10
    .param p1, "info"    # Lcom/android/server/wm/floathandle/FloatHandleInfo;

    .line 356
    const/4 v0, 0x0
"""
new2 = """.method private updateInfoMapForAdd(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 10
    .param p1, "info"    # Lcom/android/server/wm/floathandle/FloatHandleInfo;

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-nez v0, :cond_flexwin_map_old

    invoke-static {p0, p1}, Lcom/android/server/wm/FloatHandleController;->flexwinUpdateMapForAddLively(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    return-void

    :cond_flexwin_map_old
    .line 356
    const/4 v0, 0x0
"""
assert s.count(old2) == 1, s.count(old2)
s = s.replace(old2, new2)

# ---------- 3. 追加辅助方法与内部类引用 ----------
helpers = r"""
.method private static flexwinFillSnapshot(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 9

    :try_start_fs
    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_fs_end

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    const/4 v2, 0x1

    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/ActivityTaskManagerService;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;

    move-result-object v0

    if-eqz v0, :cond_fs_end

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget v2, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    iget-object v3, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v3}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;

    move-result-object v3

    iget-object v4, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    invoke-virtual {v4}, Lcom/android/server/wm/FlexibleTaskInfo;->getScale()F

    move-result v4

    iget-object v5, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    iget-object v6, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->icon:Landroid/graphics/Bitmap;

    invoke-static/range {v0 .. v6}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->getTaskSnapshotWithScale(Landroid/window/TaskSnapshot;Lcom/android/server/wm/ActivityTaskManagerService;ILandroid/graphics/Rect;FLandroid/content/Context;Landroid/graphics/Bitmap;)Landroid/graphics/Bitmap;

    move-result-object v0

    iput-object v0, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->snapShot:Landroid/graphics/Bitmap;

    :cond_fs_end
    return-void
    :try_end_fs
    .catch Ljava/lang/Throwable; {:try_start_fs .. :try_end_fs} :catch_fs

    :catch_fs
    move-exception v0

    const-string v1, "LivelyPort"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "fillSnapshot fail "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v1, v2}, Landroid/util/Slog;->e(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method


.method private static flexwinLivelyDispatch(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 6

    :try_start_ld
    iget v0, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v1, 0x1

    if-ne v0, v1, :cond_ld_end

    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :cond_ld_end

    invoke-virtual {p0, p1, v1}, Lcom/android/server/wm/FloatHandleController;->dispatchLivelyStateChange(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V

    :cond_ld_end
    return-void
    :try_end_ld
    .catch Ljava/lang/Throwable; {:try_start_ld .. :try_end_ld} :catch_ld

    :catch_ld
    move-exception v0

    const-string v1, "LivelyPort"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "livelyDispatch fail "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v1, v2}, Landroid/util/Slog;->e(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method


.method private static flexwinUpdateMapForAddLively(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 9

    const/4 v0, 0x0

    invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I

    move-result v1

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController;->mFloatHandleInfoList:Ljava/util/concurrent/CopyOnWriteArrayList;

    invoke-virtual {v2}, Ljava/util/concurrent/CopyOnWriteArrayList;->size()I

    move-result v2

    iget v3, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v4, 0x1

    if-ne v3, v4, :cond_lm_static

    const/4 v3, 0x2

    if-eq v1, v3, :cond_lm_insert0

    add-int/lit8 v3, v1, -0x1

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mFloatHandleInfoList:Ljava/util/concurrent/CopyOnWriteArrayList;

    invoke-virtual {v4, v3}, Ljava/util/concurrent/CopyOnWriteArrayList;->get(I)Ljava/lang/Object;

    move-result-object v3

    check-cast v3, Lcom/android/server/wm/floathandle/FloatHandleInfo;

    const/4 v4, 0x1

    invoke-direct {p0, v3, v4}, Lcom/android/server/wm/FloatHandleController;->changeToStatic(Lcom/android/server/wm/floathandle/FloatHandleInfo;Z)I

    :cond_lm_insert0
    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mFloatHandleInfoList:Ljava/util/concurrent/CopyOnWriteArrayList;

    const/4 v4, 0x0

    invoke-virtual {v3, v4, p1}, Ljava/util/concurrent/CopyOnWriteArrayList;->add(ILjava/lang/Object;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    new-instance v4, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;

    const/4 v5, 0x0

    invoke-direct {v4, p0, v5, p1}, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;-><init>(Lcom/android/server/wm/FloatHandleController;ILcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-virtual {v3, v4}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    goto :goto_lm_lock

    :cond_lm_static
    invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->getLimitMaxFloatNum()I

    move-result v3

    if-ge v2, v3, :cond_lm_add

    add-int/lit8 v3, v2, -0x1

    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mFloatHandleInfoList:Ljava/util/concurrent/CopyOnWriteArrayList;

    invoke-virtual {v4, v3}, Ljava/util/concurrent/CopyOnWriteArrayList;->remove(I)Ljava/lang/Object;

    move-result-object v3

    check-cast v3, Lcom/android/server/wm/floathandle/FloatHandleInfo;

    move-object v0, v3

    :cond_lm_add
    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mFloatHandleInfoList:Ljava/util/concurrent/CopyOnWriteArrayList;

    invoke-virtual {v3, v1, p1}, Ljava/util/concurrent/CopyOnWriteArrayList;->add(ILjava/lang/Object;)V

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    new-instance v4, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;

    invoke-direct {v4, p0, v1, p1}, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;-><init>(Lcom/android/server/wm/FloatHandleController;ILcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-virtual {v3, v4}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    if-eqz v0, :goto_lm_lock

    iget-object v3, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v3, v3, Lcom/android/server/wm/ActivityTaskManagerService;->mUiHandler:Lcom/android/server/wm/ActivityTaskManagerService$UiHandler;

    new-instance v4, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;

    invoke-direct {v4, p0, v0}, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;-><init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-virtual {v3, v4}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    :goto_lm_lock
    invoke-direct {p0, p1}, Lcom/android/server/wm/FloatHandleController;->getFloatLockContent(Lcom/android/server/wm/floathandle/FloatHandleInfo;)Ljava/lang/String;

    move-result-object v3

    invoke-direct {p0, v0}, Lcom/android/server/wm/FloatHandleController;->getFloatLockContent(Lcom/android/server/wm/floathandle/FloatHandleInfo;)Ljava/lang/String;

    move-result-object v4

    invoke-virtual {p1}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->getUserId()I

    move-result v5

    invoke-direct {p0, v3, v4, v5}, Lcom/android/server/wm/FloatHandleController;->updateFloatLockListApp(Ljava/lang/String;Ljava/lang/String;I)V

    return-void
.end method
"""

s = s.rstrip() + '\n' + helpers
io.open(P, 'w', encoding='utf-8').write(s)
print('patched FloatHandleController ok')

# ---------- 4. Runnable 内部类 ----------
d = r'work\c17_smali3\com\android\server\wm'
cls_ins = r""".class public final Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;


# instance fields
.field private final ctrl:Lcom/android/server/wm/FloatHandleController;

.field private final info:Lcom/android/server/wm/floathandle/FloatHandleInfo;

.field private final pos:I


# direct methods
.method public constructor <init>(Lcom/android/server/wm/FloatHandleController;ILcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 4

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->ctrl:Lcom/android/server/wm/FloatHandleController;

    iput p2, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->pos:I

    iput-object p3, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->info:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    return-void
.end method


# virtual methods
.method public run()V
    .registers 4

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->ctrl:Lcom/android/server/wm/FloatHandleController;

    iget-object v0, v0, Lcom/android/server/wm/FloatHandleController;->mFloatManager:Lcom/android/server/wm/floathandle/FloatHandleViewManager;

    if-eqz v0, :cond_end

    iget v1, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->pos:I

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController$FlexwinInsertRunnable;->info:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->notifyItemInserted(ILcom/android/server/wm/floathandle/FloatHandleInfo;)V

    invoke-virtual {v0, v1}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->scrollToPosition(I)V

    :cond_end
    return-void
.end method
"""
cls_rem = r""".class public final Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;


# instance fields
.field private final ctrl:Lcom/android/server/wm/FloatHandleController;

.field private final info:Lcom/android/server/wm/floathandle/FloatHandleInfo;


# direct methods
.method public constructor <init>(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V
    .registers 3

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;->ctrl:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;->info:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    return-void
.end method


# virtual methods
.method public run()V
    .registers 3

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;->ctrl:Lcom/android/server/wm/FloatHandleController;

    iget-object v0, v0, Lcom/android/server/wm/FloatHandleController;->mFloatManager:Lcom/android/server/wm/floathandle/FloatHandleViewManager;

    if-eqz v0, :cond_end

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$FlexwinRemoveRunnable;->info:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    invoke-virtual {v0, v1}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->notifyItemRemoved(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V

    :cond_end
    return-void
.end method
"""
io.open(os.path.join(d, 'FloatHandleController$FlexwinInsertRunnable.smali'), 'w', encoding='utf-8').write(cls_ins)
io.open(os.path.join(d, 'FloatHandleController$FlexwinRemoveRunnable.smali'), 'w', encoding='utf-8').write(cls_rem)
print('wrote runnable classes')
