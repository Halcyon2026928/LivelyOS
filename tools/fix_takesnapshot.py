# -*- coding: utf-8 -*-
import io

P = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali'

with io.open(P, 'r', encoding='utf-8', newline='') as f:
    s = f.read()

old = (
'    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;\n'
'\n'
'    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I\n'
'\n'
'    const/4 v2, 0x1\n'
'\n'
'    invoke-virtual {v0, v1, v2}, Lcom/android/server/wm/ActivityTaskManagerService;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;\n'
'\n'
'    move-result-object v3\n'
)

new = (
'    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/ActivityTaskManagerService;->getTaskSnapshotManager()Landroid/window/ITaskSnapshotManager;\n'
'\n'
'    iget v1, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I\n'
'\n'
'    const/4 v2, 0x1\n'
'\n'
'    invoke-interface {v0, v1, v2}, Landroid/window/ITaskSnapshotManager;->takeTaskSnapshot(IZ)Landroid/window/TaskSnapshot;\n'
'\n'
'    move-result-object v3\n'
)

print('occurrences =', s.count(old))
assert s.count(old) == 1, 'anchor not unique'

s = s.replace(old, new, 1)
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('patched takeTaskSnapshot -> ITaskSnapshotManager, +4 lines')
