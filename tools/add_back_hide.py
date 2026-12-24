# -*- coding: utf-8 -*-
# 在 QuickBackInputPolicy.shouldTriggerBackKeyEvent 入口插 lively 收坞窗（侧滑返回入口）
import io, sys, os

F = r'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\QuickBackInputPolicy.smali'

anchor = (
    '.method public shouldTriggerBackKeyEvent(Lcom/android/server/policy/WindowManagerPolicy$WindowState;)Z\r\n'
    '    .registers 22\r\n'
    '    .param p1, "focusWin"    # Lcom/android/server/policy/WindowManagerPolicy$WindowState;\r\n'
    '\r\n'
    '    .line 690\r\n'
)

inject = (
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

with io.open(F, 'r', encoding='utf-8', newline='') as fh:
    src = fh.read()

if 'cond_lively_back_gate' in src:
    print('ALREADY_PATCHED')
    sys.exit(0)

n = src.count(anchor)
print('anchor_hits=%d' % n)
if n != 1:
    print('ANCHOR_FAIL')
    sys.exit(1)

out = src.replace(anchor, inject, 1)

with io.open(F, 'w', encoding='utf-8', newline='') as fh:
    fh.write(out)

added = inject.count('\r\n') - anchor.count('\r\n')
print('added_lines=%d removed_lines=0' % added)
print('OK')