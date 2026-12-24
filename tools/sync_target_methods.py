import io

T = r'work\cmp_target'
O = r'work\c17_smali3'

pairs = [
    (r'\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali',
     '.method private getFloatHandleInfo(Lcom/android/server/wm/FlexibleTaskInfo;Landroid/graphics/Rect;Lcom/android/server/wm/FloatHandleController;Z)Lcom/android/server/wm/floathandle/FloatHandleInfo;'),
    (r'\com\android\server\wm\FloatHandleController.smali',
     '.method private static flexwinUpdateMapForAddLively(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;)V'),
]

def block(s, sig):
    i = s.index(sig)
    j = s.index('.end method', i) + len('.end method')
    return s[i:j]

for rel, sig in pairs:
    tp = T + rel
    op = O + rel
    ts = io.open(tp, encoding='utf-8').read()
    os_ = io.open(op, encoding='utf-8').read()
    tb = block(ts, sig)
    ob = block(os_, sig)
    if tb == ob:
        print('same:', rel)
        continue
    os_ = os_.replace(ob, tb, 1)
    io.open(op, 'w', encoding='utf-8', newline='\n').write(os_)
    print('replaced method in', rel)
    print(' removed lines:', ob.count('\n'), ' ->', tb.count('\n'))
