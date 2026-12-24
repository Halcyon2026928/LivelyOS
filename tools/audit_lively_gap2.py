# -*- utf-8 -*-
import os, io, re

A = r'D:\灵动窗口_3820\build\_cmp0309\new\com\android\server\wm\floathandle'
B = r'work\audit_lively4\com\android\server\wm\floathandle'
C = r'D:\灵动窗口_3820\build\_cmp0309\new\com\android\server\wm\floathandle'
D = r'work\c17_smali3\com\android\server\wm\floathandle'


def methods(path):
    if not os.path.exists(path):
        return None
    t = io.open(path, encoding='utf-8').read()
    return set(re.findall(r'^\.method[^\n]*?([\w$<>]+)\(', t, re.M))


KEY = [
    'LivelyFloatHandleView.smali',
    'LivelyFloatHandleViewManager.smali',
    'LivelyUi.smali',
    'LivelyFloatHandleView$MySurfaceView.smali',
    'LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter.smali',
    'LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter$4.smali',
    'LivelyFloatHandleView$FloatHandleRecyclerLivelyViewHolder.smali',
    'LivelyFloatHandleView$FloatHandleRecyclerStaticViewHolder.smali',
    'FloatHandleInfo.smali',
    'LivelyViewFpsPolicy.smali',
    'LivelyDefaultStatePolicy.smali',
    'LivelyCardOutlineProvider.smali',
    'LivelyPopAdapter.smali',
    'LivelyNotificationHelper.smali',
    'LivelyFloatStatisticHelper.smali',
    'OplusLivelyFloatConfigHelper.smali',
]
print('== lively 类在两边的对应情况（3820 floathandle vs 我们 audit_lively4） ==')
for f in KEY:
    a = os.path.join(A, f)
    b = os.path.join(B, f)
    ma, mb = methods(a), methods(b)
    print(f.ljust(62), '3820:', ('-' if ma is None else len(ma)), ' ported:', ('-' if mb is None else len(mb)))

print('\n== 关键方法对照（3820 Lively* vs 我们的） ==')
for f in ['LivelyFloatHandleView.smali', 'LivelyFloatHandleViewManager.smali', 'LivelyUi.smali',
          'LivelyFloatHandleView$MySurfaceView.smali', 'LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter$4.smali']:
    ma = methods(os.path.join(A, f)) or set()
    mb = methods(os.path.join(B, f)) or set()
    missing = sorted(ma - mb)
    print('\n', f, '| 3820', len(ma), '| ours', len(mb), '| 缺', len(missing))
    for m in missing:
        print('    MISS', m)
