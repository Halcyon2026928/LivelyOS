# -*- coding: utf-8 -*-
"""解析 payload jar 内全部 dex 的 类/方法名/字段名，作为 C17 完整符号表，再核对 donor 待补方法的依赖。"""
import io
import os
import pickle
import re
import struct
import zipfile

JAR = r'D:\灵动窗口_5200\work\out\oplus-services_cardprobe_20261212.jar'
CACHE = r'D:\灵动窗口_5200\work\out\jar_sym2.pkl'
DONOR = r'C:\Temp\lv5200sep\donor_op3'


def uleb(d, off):
    res = 0
    shift = 0
    while True:
        b = d[off]
        off += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            return res, off
        shift += 7


def parse_dex(d):
    s_size, s_off = struct.unpack_from('<II', d, 0x38)
    t_size, t_off = struct.unpack_from('<II', d, 0x40)
    f_size, f_off = struct.unpack_from('<II', d, 0x50)
    m_size, m_off = struct.unpack_from('<II', d, 0x58)
    cache = {}

    def s_at(i):
        v = cache.get(i)
        if v is None:
            o, = struct.unpack_from('<I', d, s_off + i * 4)
            n, p = uleb(d, o)
            v = d[p:p + n].decode('utf-8', 'replace')
            cache[i] = v
        return v

    types = []
    for i in range(t_size):
        idx, = struct.unpack_from('<I', d, t_off + i * 4)
        types.append(s_at(idx))

    out = {}
    for i in range(m_size):
        cidx, pidx, nidx = struct.unpack_from('<HHI', d, m_off + i * 8)
        e = out.setdefault(types[cidx], [set(), set()])
        e[1].add(s_at(nidx))
    for i in range(f_size):
        cidx, tidx, nidx = struct.unpack_from('<HHI', d, f_off + i * 8)
        e = out.setdefault(types[cidx], [set(), set()])
        e[0].add(s_at(nidx) + ':' + types[tidx])
    return out


def build():
    sym = {}
    with zipfile.ZipFile(JAR) as z:
        for n in z.namelist():
            if not n.endswith('.dex'):
                continue
            part = parse_dex(z.read(n))
            for k, v in part.items():
                e = sym.setdefault(k, [set(), set()])
                e[0].update(v[0])
                e[1].update(v[1])
            print('  %s -> %d 类' % (n, len(part)))
    return sym


if os.path.exists(CACHE):
    sym = pickle.load(open(CACHE, 'rb'))
    print('cache: %d 类' % len(sym))
else:
    sym = build()
    pickle.dump(sym, open(CACHE, 'wb'))
    print('built: %d 类' % len(sym))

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

REF = re.compile(r'(?:iget|iput|sget|sput)[\w\-/]*\s+[vp]\d+,\s*[vp]\d+,\s*(L[^;]+;)->([\w$]+):(\S+)')
INV = re.compile(r'invoke-[\w/\-]+\s+\{[^}]*\},\s*(L[^;]+;)->([\w<>\$]+)\(')


def body(path, sig):
    lines = io.open(os.path.join(DONOR, path), 'r', encoding='utf-8', errors='replace').read().splitlines()
    started = False
    out = []
    for line in lines:
        if not started and line.startswith('.method') and sig in line:
            started = True
            continue
        if started:
            if line.startswith('.end method'):
                break
            out.append(line)
    return out


for path, sig in TARGETS:
    b = body(path, sig)
    miss_f, miss_m, ext = set(), set(), set()
    for line in b:
        for m in REF.finditer(line):
            cls, name, typ = m.group(1), m.group(2), m.group(3)
            e = sym.get(cls)
            if e is None:
                ext.add('F:' + cls.split('/')[-1].rstrip(';'))
            elif name + ':' + typ not in e[0]:
                miss_f.add('%s->%s' % (cls.split('/')[-1].rstrip(';'), name))
        for m in INV.finditer(line):
            cls, name = m.group(1), m.group(2)
            cls = cls if cls.endswith(';') else cls + ';'
            e = sym.get(cls)
            if e is None:
                ext.add('M:' + cls.split('/')[-1].rstrip(';'))
            elif name not in e[1]:
                miss_m.add('%s->%s' % (cls.split('/')[-1].rstrip(';'), name))
    print('%-42s 行=%3d | 缺字段 %d %s | 缺方法 %d %s | jar外 %d' % (
        sig.split('(')[0], len(b), len(miss_f), sorted(miss_f), len(miss_m), sorted(miss_m), len(ext)))
