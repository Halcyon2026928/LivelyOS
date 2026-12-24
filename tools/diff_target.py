import difflib, io, sys

def rd(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read().splitlines()

for f in [r'com\android\server\wm\floathandle\FloatHandleViewManager.smali',
          r'com\android\server\wm\FloatHandleController.smali',
          r'com\android\server\wm\FlexibleTaskController.smali']:
    a = rd(r'D:\灵动窗口_5200\work\cmp_target\\' + f)
    b = rd(r'D:\灵动窗口_5200\work\c17_smali3\\' + f)
    d = list(difflib.unified_diff(a, b, 'target', 'ours', n=3, lineterm=''))
    out = r'D:\灵动窗口_5200\work\diff_' + f.split('\\')[-1] + '.txt'
    io.open(out, 'w', encoding='utf-8').write('\n'.join(d))
    print(f, len(d), '->', out)
