# -*- utf-8 -*-
import os, io, re

A = r'D:\灵动窗口_3820\build\_cmp0309\new\com\android\server\wm\floathandle'
B = r'work\audit_lively4\com\android\server\wm\floathandle'
C = r'D:\灵动窗口_3820\build\_cmp0309\new\com\android\server\wm'
D = r'work\c17_smali3\com\android\server\wm'


def names(d):
    if not os.path.isdir(d):
        return set()
    return set(f[:-6] for f in os.listdir(d) if f.endswith('.smali'))


a, b = names(A), names(B)
print('=== 3820 floathandle 类数:', len(a), ' C17 audit_lively4:', len(b))
print('\n--- 我们移植清单里缺的 3820 类 ---')
for n in sorted(a - b):
    print('  MISSING', n)
print('\n--- 我们多带的类 ---')
for n in sorted(b - a):
    print('  EXTRA  ', n)

# 关键方法检查
def methods(path):
    if not os.path.exists(path):
        return set()
    t = io.open(path, encoding='utf-8').read()
    return set(re.findall(r'^\.method[^\n]*?([\w$<>]+)\(', t, re.M))


KEY = {
    'FloatHandleController.smali': [
        'addFloatHandle', 'updateInfoMapForAdd', 'changeToLively', 'changeToStatic',
        'dispatchLivelyStateChange', 'getLivelySize', 'getLivelyList', 'getTaskSurfaceControl',
        'startActivityByFloatInfo', 'moveLivelyToFront', 'hideLivelyPanel', 'hideLivelyPanelDelay',
        'changeAllToStatic', 'updateFocusToThisApp', 'updateFocusToNextApp', 'removeAllStaticFloatHandle',
    ],
    'floathandle/FloatHandleInfo.smali': ['getFloatRect', 'setFloatRect', 'isStaticToFlexibleOrFullScreen', 'copy'],
    'floathandle/FloatHandleViewManager.smali': ['hideLivelyPanel', 'onFloatHandleViewSingleTapUp', 'setViewVisible', 'hideFloatHandleView', 'showFloatHandleView'],
    'floathandle/LivelyFloatHandleViewManager.smali': ['showView', 'hideView', 'onItemClick', 'onItemDoubleClick', 'getTaskSnapshotWithScale', 'getAppIconSnapshot'],
    'floathandle/LivelyFloatHandleView.smali': ['initView', 'createAnimation', 'createHideAnimation', 'onBackInvoked', 'confirmClickRect', 'onItemClick'],
    'floathandle/LivelyUi.smali': ['item', 'itemWPortrait', 'viewWPortrait', 'dp'],
}
for f, ms in KEY.items():
    p1 = os.path.join(C, f)
    p2 = os.path.join(D, f)
    m1, m2 = methods(p1), methods(p2)
    print('\n===', f)
    print('   3820 方法数', len(m1), '| C17 方法数', len(m2))
    for m in ms:
        print('   ', m.ljust(34), '3820:', 'Y' if m in m1 else '-', ' C17:', 'Y' if m in m2 else '-')
