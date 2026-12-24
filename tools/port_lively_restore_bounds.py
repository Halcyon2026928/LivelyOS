# -*- coding: utf-8 -*-
import io, os

P = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali'

with io.open(P, 'r', encoding='utf-8', newline='') as f:
    s = f.read()

if 'cond_lively_restore_end' in s:
    print('already patched, skip')
    raise SystemExit

anchor = (
'    const-string v0, "android:activity.mZoomLaunchFlags"\n'
'\n'
'    const/4 v5, 0x4\n'
'\n'
'    invoke-virtual {v4, v0, v5}, Landroid/os/Bundle;->putInt(Ljava/lang/String;I)V\n'
'\n'
'    .line 1096\n'
'    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getScale()F\n'
'\n'
'    move-result v5\n'
'\n'
'    .line 1097\n'
'    .local v5, "scale":F\n'
'    new-instance v0, Landroid/graphics/Rect;\n'
)

print('anchor count =', s.count(anchor))
assert s.count(anchor) == 1, 'anchor not unique'

block = (
'    const/4 v6, 0x0\n'
'\n'
'    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;\n'
'\n'
'    move-result-object v0\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z\n'
'\n'
'    move-result v0\n'
'\n'
'    if-eqz v0, :cond_lively_restore_end\n'
'\n'
'    invoke-virtual {v2}, Lcom/android/server/wm/floathandle/FloatHandleInfo;->isStaticToLively()Z\n'
'\n'
'    move-result v0\n'
'\n'
'    if-nez v0, :cond_lively_restore_end\n'
'\n'
'    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getOriginLaunchBounds()Landroid/graphics/Rect;\n'
'\n'
'    move-result-object v0\n'
'\n'
'    if-eqz v0, :cond_lively_restore_end\n'
'\n'
'    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getLaunchBounds()Landroid/graphics/Rect;\n'
'\n'
'    move-result-object v0\n'
'\n'
'    iget-object v7, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v7}, Lcom/android/server/wm/FlexibleTaskInfo;->getOriginLaunchBounds()Landroid/graphics/Rect;\n'
'\n'
'    move-result-object v7\n'
'\n'
'    invoke-virtual {v0, v7}, Landroid/graphics/Rect;->set(Landroid/graphics/Rect;)V\n'
'\n'
'    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v0, v6}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V\n'
'\n'
'    :cond_lively_restore_end\n'
'    new-instance v0, Landroid/graphics/Rect;\n'
)

new_anchor = (
'    const-string v0, "android:activity.mZoomLaunchFlags"\n'
'\n'
'    const/4 v5, 0x4\n'
'\n'
'    invoke-virtual {v4, v0, v5}, Landroid/os/Bundle;->putInt(Ljava/lang/String;I)V\n'
'\n'
'    .line 1096\n'
'    iget-object v0, v2, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;\n'
'\n'
'    invoke-virtual {v0}, Lcom/android/server/wm/FlexibleTaskInfo;->getScale()F\n'
'\n'
'    move-result v5\n'
'\n'
'    .line 1097\n'
'    .local v5, "scale":F\n'
    + block
)

s = s.replace(anchor, new_anchor, 1)
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(s)

added = block.count('\n')
print('patched, added lines =', added)
