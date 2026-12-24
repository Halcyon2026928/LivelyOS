# -*- coding: utf-8 -*-
"""盘点 donor 待补方法在 C17 侧的依赖缺口（字段/方法/类）。"""
import io
import os
import re

DONOR = r'C:\Temp\lv5200sep\donor_op3'
C17_ROOTS = [r'D:\灵动窗口_5200\work\c17_smali3', r'D:\灵动窗口_5200\work\smali4_cur']

TARGETS = [
    ('com/android/server/wm/FloatHandleController.smali', 'onActivityResumed(Lcom/android/server/wm/ActivityRecord;Lcom/android/server/wm/Task;)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'onExchangeFinishTransition()V'),
    ('com/android/server/wm/FloatHandleController.smali', 'onExchangeFinishTransition(Lcom/android/server/wm/Task;)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'restoreTaskParentFromSurfaceView(I)V'),
    ('com/android/server/wm/FloatHandleController$TaskStackListenerImpl.smali', 'onTaskSnapshotChanged(ILandroid/window/TaskSnapshot;)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'isSupporLively(Ljava/lang/String;)Z'),
    ('com/android/server/wm/FloatHandleController.smali', 'isStaticToLively(I)Z'),
    ('com/android/server/wm/FloatHandleController.smali', 'isLivelyToFullScreen(I)Z'),
    ('com/android/server/wm/FloatHandleController.smali', 'getStaticSize()I'),
    ('com/android/server/wm/FloatHandleController.smali', 'removeAllStaticFloatHandle()V'),
    ('com/android/server/wm/FloatHandleController.smali', 'checkIfNeedExitStatic(I)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'getPendingFloatHandleInfo()Lcom/android/server/wm/floathandle/FloatHandleInfo;'),
    ('com/android/server/wm/FloatHandleController.smali', 'notifyMiniRunWhenFloatAdd(I)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'getMultiIconContainerHeight()I'),
    ('com/android/server/wm/FloatHandleController.smali', 'adjustFloatRect(ILandroid/graphics/Rect;Landroid/graphics/Rect;)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'prepareFullScreenStartBundle(Landroid/os/Bundle;Lcom/android/server/wm/Task;)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'screenTurnedOff(I)V'),
    ('com/android/server/wm/FloatHandleController.smali', 'unregisterLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z'),
    ('com/android/server/wm/FloatHandleController.smali', 'isInFloatingListNoLock(I)Z'),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', 'monitorOutsideTouches()V'),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', 'unMonitorOutsideTouches()V'),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', 'shouldShowSingleLivelyCollapsedIcon()Z'),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', 'syncIconListOnLivelyItemRemoved(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V'),
    ('com/android/server/wm/floathandle/FloatHandleView.smali', 'updateForDoubleIconReduceToHalf()V'),
    ('com/android/server/wm/floathandle/FloatHandleViewManager.smali', 'getFloatHandleViewPoint()Landroid/graphics/Point;'),
    ('com/android/server/wm/floathandle/FloatHandleViewManager.smali', 'onConfigurationChange(Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V'),
    ('com/android/server/wm/FlexibleFloatHandleAnimationSpec.smali', 'setSurfaceTransactionSafely(Ljava/util/function/Consumer;)V'),
]

CLS = re.compile(r'^\.class\s+(?:[\w\-]+\s+)*(L[^;]+;)\s*$')
FLD = re.compile(r'^\.field\s+(?:[\w\- ]*?)([\w$]+):(\S+)\s*$')
MTH = re.compile(r'^\.method\s+(?:[\w\- ]*?)([\w<>\$]+)\((.*?)\)(.*)$')
REF = re.compile(r'(?:iget|iput|sget|sput)[\w\-/]*\s+[vp]\d+,\s*[vp]\d+,\s*(L[^;]+;)->([\w$]+):(\S+)')
INV = re.compile(r'invoke-[\w/\-]+\s+\{[^}]*\},\s*(L[^;]+;)->([\w<>\$]+)\((.*?)\)(\S+)')
TYP = re.compile(r'(?:new-instance|check-cast|const-class)\s+[vp]\d+,\s*(L[^;]+;)')


def index(root):
    idx = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'):
                continue
            p = os.path.join(dp, f)
            t = io.open(p, 'r', encoding='utf-8', errors='replace').read()
            cls = None
            fields, methods = set(), set()
            for line in t.splitlines():
                if cls is None and line.startswith('.class'):
                    m = CLS.match(line.strip())
                    if m:
                        cls = m.group(1)
                elif line.startswith('.field'):
                    m = FLD.match(line.strip())
                    if m:
                        fields.add(m.group(1) + ':' + m.group(2))
                elif line.startswith('.method'):
                    m = MTH.match(line)
                    if m:
                        methods.add(m.group(1) + '(' + m.group(2) + ')' + m.group(3).strip())
            if cls:
                e = idx.setdefault(cls, [set(), set()])
                e[0].update(fields)
                e[1].update(methods)
    return idx


def body(path, sig):
    t = io.open(path, 'r', encoding='utf-8', errors='replace').read().splitlines()
    head = '.method'
    started = False
    out = []
    for line in t:
        if not started and line.startswith('.method') and sig in line:
            started = True
        elif started:
            if line.startswith('.end method'):
                break
            out.append(line)
    return out


c17 = {}
for r in C17_ROOTS:
    for k, v in index(r).items():
        e = c17.setdefault(k, [set(), set()])
        e[0].update(v[0])
        e[1].update(v[1])

print('C17 索引: %d 类' % len(c17))
for path, sig in TARGETS:
    full = os.path.join(DONOR, path)
    b = body(full, sig)
    own = 'L' + path.replace('.smali', ';').replace('\\', '/')
    miss_f, miss_m, miss_c = [], [], []
    for line in b:
        for m in REF.finditer(line):
            tcls, fname, ftype = m.group(1), m.group(2), m.group(3)
            e = c17.get(tcls)
            if not e:
                miss_c.append(tcls)
            elif fname + ':' + ftype not in e[0]:
                miss_f.append('%s->%s:%s' % (tcls.split('/')[-1].rstrip(';'), fname, ftype))
        for m in INV.finditer(line):
            tcls, mname, ps, rs = m.group(1), m.group(2), m.group(3), m.group(4)
            e = c17.get(tcls)
            if not e:
                miss_c.append(tcls)
                continue
            if not any(x.startswith(mname + '(') for x in e[1]):
                miss_m.append('%s->%s' % (tcls.split('/')[-1].rstrip(';'), mname))
        for m in TYP.finditer(line):
            tcls = m.group(1)
            if tcls not in c17:
                miss_c.append(tcls)
    print('\n%-58s 行=%d' % (sig.split('(')[0] + '  @' + path.split('/')[-1], len(b)))
    print('  缺字段 %d: %s' % (len(set(miss_f)), sorted(set(miss_f))[:6]))
    print('  缺方法 %d: %s' % (len(set(miss_m)), sorted(set(miss_m))[:6]))
    print('  缺类   %d: %s' % (len(set(miss_c)), sorted(set(miss_c))[:4]))
