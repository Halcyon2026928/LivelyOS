# -*- coding: utf-8 -*-
"""把 donor 里 C17 缺失的方法整块搬到 C17 对应类（只补方法体，不接线）。"""
import io
import os
import re

DONOR = r'C:\Temp\lv5200sep\donor_op3'
C17_3 = r'D:\灵动窗口_5200\work\c17_smali3'
C17_4 = r'D:\灵动窗口_5200\work\smali4_cur'

PLAN = [
    # (donor 相对路径, C17 根, 类相对路径, [方法签名片段])
    ('com/android/server/wm/FloatHandleController.smali', C17_3,
     'com/android/server/wm/FloatHandleController.smali',
     ['onActivityResumed(Lcom/android/server/wm/ActivityRecord;Lcom/android/server/wm/Task;)V',
      'onExchangeFinishTransition()V',
      'onExchangeFinishTransition(Lcom/android/server/wm/Task;)V',
      'restoreTaskParentFromSurfaceView(I)V',
      'isSupporLively(Ljava/lang/String;)Z',
      'isStaticToLively(I)Z',
      'isLivelyToFullScreen(I)Z',
      'getStaticSize()I',
      'removeAllStaticFloatHandle()V',
      'checkIfNeedExitStatic(I)V',
      'getPendingFloatHandleInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;',
      'notifyMiniRunWhenFloatAdd(I)V',
      'getMultiIconContainerHeight()I',
      'adjustFloatRect(ILandroid/graphics/Rect;Landroid/graphics/Rect;)V',
      'screenTurnedOff(I)V',
      'unregisterLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z',
      'isInFloatingListNoLock(I)Z']),
    ('com/android/server/wm/FloatHandleController$TaskStackListenerImpl.smali', C17_3,
     'com/android/server/wm/FloatHandleController$TaskStackListenerImpl.smali',
     ['onTaskSnapshotChanged(ILandroid/window/TaskSnapshot;)V']),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', C17_3,
     'com/android/server/wm/floathandle/FloatHandleView.smali',
     ['shouldShowSingleLivelyCollapsedIcon()Z',
      'syncIconListOnLivelyItemRemoved(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V',
      'updateForDoubleIconReduceToHalf()V']),
    ('com/android/server/wm/floathandle/FloatHandleViewManager.smali', C17_3,
     'com/android/server/wm/floathandle/FloatHandleViewManager.smali',
     ['getFloatHandleViewPoint()Landroid/graphics/Point;',
      'onConfigurationChange(Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V']),
    ('com/android/server/wm/FlexibleFloatHandleAnimationSpec.smali', C17_3,
     'com/android/server/wm/FlexibleFloatHandleAnimationSpec.smali',
     ['setSurfaceTransactionSafely(Ljava/util/function/Consumer;)V']),
]


def extract(path, sig):
    lines = io.open(path, 'r', encoding='utf-8', errors='replace').read().splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith('.method') and sig in line:
            start = i
            break
    if start is None:
        return None
    end = start
    while end < len(lines) and lines[end].strip() != '.end method':
        end += 1
    return lines[start:end + 1]


total = 0
for dpath, root, rel, sigs in PLAN:
    donor_full = os.path.join(DONOR, dpath)
    tgt = os.path.join(root, rel)
    text = io.open(tgt, 'r', encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in text else '\n'
    added, blocks = [], []
    for sig in sigs:
        blk = extract(donor_full, sig)
        if not blk:
            print('  !! donor 没找到 %s' % sig)
            continue
        head = next(l for l in blk if l.startswith('.method'))
        if head.strip() in text:
            print('  == 目标已有，跳过 %s' % sig)
            continue
        blocks.append(nl.join(blk))
        added.append((sig, len(blk)))
    if not blocks:
        continue
    body = nl + nl.join(blocks) + nl
    idx = text.rfind('.end class')
    if idx > 0:
        text = text[:idx] + body + nl + text[idx:]
    else:
        text = text.rstrip('\r\n') + nl + body
    io.open(tgt, 'w', encoding='utf-8', newline='').write(text)
    total += sum(n for _, n in added)
    print('%s  +%d 方法 / +%d 行' % (rel.split('/')[-1], len(added), sum(n for _, n in added)))
    for sig, n in added:
        print('    - %s (%d 行)' % (sig.split('(')[0], n))

print('\n合计新增 %d 行' % total)
