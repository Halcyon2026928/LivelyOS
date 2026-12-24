# -*- coding: utf-8 -*-
"""对 donor 有、C17 smoke 里没出现的名字做全量搜索，判断是否搬到其它类或真缺。"""
import io
import os
import re

ROOTS = [r'D:\灵动窗口_5200\work\c17_smali3', r'D:\灵动窗口_5200\work\smali4_cur']
NAMES = [
    'setSurfaceTransactionSafely', 'onTaskSnapshotChanged',
    'adjustFloatRect', 'checkIfNeedExitStatic', 'getMultiIconContainerHeight',
    'getPendingFloatHandleInfo', 'getStaticSize', 'isInFloatingListNoLock',
    'isLivelyToFullScreen', 'isStaticToLively', 'isSupporLively',
    'notifyMiniRunWhenFloatAdd', 'onActivityResumed', 'onExchangeFinishTransition',
    'prepareFullScreenStartBundle', 'removeAllStaticFloatHandle',
    'restoreTaskParentFromSurfaceView', 'restoreTaskParent', 'screenTurnedOff',
    'screenTurnedOn', 'unregisterLivelyStateChange',
    'onInputEvent', 'onViewAttachedToWindow', 'onViewDetachedFromWindow',
    'monitorOutsideTouches', 'unMonitorOutsideTouches',
    'shouldShowSingleLivelyCollapsedIcon', 'syncIconListOnLivelyItemRemoved',
    'updateForDoubleIconReduceToHalf', 'onViewAttached', 'onViewDetached',
    'getFloatHandleViewPoint', 'onConfigurationChange', 'getCurrentMode',
]

files = []
for r in ROOTS:
    for dp, _, fs in os.walk(r):
        for f in fs:
            if f.endswith('.smali'):
                files.append(os.path.join(dp, f))

texts = []
for p in files:
    texts.append((p, io.open(p, 'r', encoding='utf-8', errors='replace').read()))

print('扫描 %d 个 smali' % len(texts))
for n in NAMES:
    defs = []
    calls = []
    for p, t in texts:
        if '.method' in t and re.search(r'^\.method[^\n]*\s' + re.escape(n) + r'\(', t, re.M):
            defs.append(os.path.basename(p))
        if '->' + n + '(' in t:
            calls.append(os.path.basename(p))
    flag = 'REAL-MISS' if not defs and not calls else ('elsewhere' if defs else 'call-only')
    print('%-40s %-12s defs=%s calls=%d %s' % (n, flag, ','.join(sorted(set(defs))[:4]), len(set(calls)),
                                               ('' if flag != 'REAL-MISS' else '')))
