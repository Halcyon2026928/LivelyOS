# -*- coding: utf-8 -*-
# 回撤 QuickBackInputPolicy 里的 lively 收坞窗插入（回到 C17 原文）
import io, sys

F = r'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\QuickBackInputPolicy.smali'

patched = (
    '.method public shouldTriggerBackKeyEvent(Lcom/android/server/policy/WindowManagerPolicy$WindowState;)Z\r\n'
    '    .registers 22\r\n'
    '    .param p1, "focusWin"    # Lcom/android/server/policy/WindowManagerPolicy$WindowState;\r\n'
    '\r\n'
    '    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;\r\n'
    '\r\n'
    '    move-result-object v0\r\n'
    '\r\n'
    '    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupportAndEnable()Z\r\n'
    '\r\n'
    '    move-result v0\r\n'
    '\r\n'
    '    if-eqz v0, :cond_lively_back_gate\r\n'
    '\r\n'
    '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;\r\n'
    '\r\n'
    '    move-result-object v0\r\n'
    '\r\n'
    '    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->hideLivelyPanel()V\r\n'
    '\r\n'
    '    :cond_lively_back_gate\r\n'
    '\r\n'
    '    .line 690\r\n'
)

original = (
    '.method public shouldTriggerBackKeyEvent(Lcom/android/server/policy/WindowManagerPolicy$WindowState;)Z\r\n'
    '    .registers 22\r\n'
    '    .param p1, "focusWin"    # Lcom/android/server/policy/WindowManagerPolicy$WindowState;\r\n'
    '\r\n'
    '    .line 690\r\n'
)

with io.open(F, 'r', encoding='utf-8', newline='') as fh:
    src = fh.read()

if 'cond_lively_back_gate' not in src:
    print('NOT_PATCHED')
    sys.exit(0)

if src.count(patched) != 1:
    print('PATTERN_FAIL')
    sys.exit(1)

out = src.replace(patched, original, 1)
with io.open(F, 'w', encoding='utf-8', newline='') as fh:
    fh.write(out)
print('reverted: removed_blocks=1 removed_lines=18 added_lines=0')
print('OK')