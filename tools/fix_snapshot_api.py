# -*- utf-8 -*-
"""修正 flexwinFillSnapshot 的快照获取：C17 没有 ATMS.takeTaskSnapshot，
   改用 TaskSnapshotManager.getInstance().takeTaskSnapshot(taskId, true)。
   同时修正历史插桩里同样的错误调用。
"""
import io

P = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(P, encoding='utf-8').read()

old = """    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    const/4 v2, 0x1

    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/ActivityTaskManagerService;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;

    move-result-object v0

    if-eqz v0, :cond_fs_end
"""
new = """    invoke-static {}, Landroid/window/TaskSnapshotManager;->getInstance()Landroid/window/TaskSnapshotManager;

    move-result-object v0

    if-eqz v0, :cond_fs_end

    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I

    const/4 v2, 0x1

    invoke-virtual {v0, v1, v2}, Landroid/window/TaskSnapshotManager;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;

    move-result-object v0

    if-eqz v0, :cond_fs_end
"""
assert s.count(old) == 1, ('fillSnapshot anchor', s.count(old))
s = s.replace(old, new)

# 修历史插桩（返回值为 void 的预快照调用）
old2 = """    iget-object v15, v1, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget v2, v7, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {v15, v2, v0}, Lcom/android/server/wm/ActivityTaskManagerService;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;
"""
new2 = """    invoke-static {}, Landroid/window/TaskSnapshotManager;->getInstance()Landroid/window/TaskSnapshotManager;

    move-result-object v15

    iget v2, v7, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {v15, v2, v0}, Landroid/window/TaskSnapshotManager;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;
"""
if s.count(old2) == 1:
    s = s.replace(old2, new2)
    print('legacy call fixed')
else:
    print('legacy call anchors:', s.count(old2))

io.open(P, 'w', encoding='utf-8').write(s)
print('snapshot api fixed')
