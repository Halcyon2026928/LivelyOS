import difflib, io

pairs = [
    (r'work\cmp_target\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali',
     r'work\cmp_ours\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali'),
    (r'work\cmp_target\com\android\server\wm\FloatHandleController.smali',
     r'work\cmp_ours\com\android\server\wm\FloatHandleController.smali'),
    (r'work\cmp_target\com\android\server\wm\floathandle\FloatHandleViewManager.smali',
     r'work\cmp_ours\com\android\server\wm\floathandle\FloatHandleViewManager.smali'),
    (r'work\cmp_target\com\android\server\wm\FlexibleTaskController.smali',
     r'work\cmp_ours\com\android\server\wm\FlexibleTaskController.smali'),
]
import os
os.chdir(r'D:\灵动窗口_5200')
for a, b in pairs:
    A = io.open(a, encoding='utf-8').read().splitlines()
    B = io.open(b, encoding='utf-8').read().splitlines()
    d = [l for l in difflib.unified_diff(A, B, 'target', 'ours', n=4, lineterm='')]
    # 去掉纯空行噪声
    filt = [l for l in d if l.strip() not in ('', '+', '-')]
    print('=====', os.path.basename(a), len(d), 'lines')
    print('\n'.join(filt[:80]))
