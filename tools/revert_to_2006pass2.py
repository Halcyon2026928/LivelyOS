# -*- utf-8 -*-
"""源码回撤到「实时画面2006透传」那一版：撤掉 mini_run_split（notifyMiniRunWhenFloatAdd /
initState 4-2 分支 / addView 通知 / flexwinNotifyMiniRun）与 1009 补丁（flexwinPutFloatRect /
getFloatHandleViewPoint）。"""
import io, re

MGR = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
CRL = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
FTC = r'work\c17_smali3\com\android\server\wm\FlexibleTaskController.smali'

def rd(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()

def wr(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)

# ---------------- MGR ----------------
t = rd(MGR)

# 1) 删 getFloatHandleViewPoint
if 'getFloatHandleViewPoint' in t:
    i = t.index('.method public getFloatHandleViewPoint()Landroid/graphics/Point;')
    j = t.index('.end method', i) + len('.end method\n\n')
    t = t[:i] + t[j:]
    print('mgr: -getFloatHandleViewPoint')
else:
    print('mgr: getFloatHandleViewPoint absent')

# 2) 还原 exeAddFloatView 的 initState 分支
new_init = """    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v1

    if-eqz v1, :cond_lv_state_std

    const/16 v1, 0xf

    if-ne p2, v1, :cond_lv_state_std

    const/4 v1, 0x4

    const/4 v2, 0x1

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V

    goto :lv_state_done

    :cond_lv_state_std
    const/4 v1, 0x2

    const/4 v2, 0x1

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V

    :lv_state_done
"""
old_init = """    const/4 v1, 0x2

    invoke-virtual {v0, p1, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->initState(Lcom/android/server/wm/floathandle/FloatHandleInfo;II)V
"""
if ':cond_lv_state_std' in t:
    assert t.count(new_init) == 1, 'initState anchor'
    t = t.replace(new_init, old_init)
    print('mgr: -initState 4/2 split')
else:
    print('mgr: initState split absent')

# 3) 撤 addView 后的通知
m = re.search(r'    invoke-virtual \{p0\}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->addView\(\)V\n', t)
if m and 'flexwinNotifyMiniRun' in t:
    start = m.end()
    stop = t.index('    .line 183\n    :cond_6b\n    return-void\n.end method\n', start)
    t = t[:start] + "\n" + t[stop:]
    print('mgr: -addView notify')

# 4) 删 flexwinNotifyMiniRun helper（文件尾部）
if '.method private static flexwinNotifyMiniRun(' in t:
    i = t.index('.method private static flexwinNotifyMiniRun(')
    j = t.index('.end method', i) + len('.end method')
    t = t[:i].rstrip() + "\n" + t[j:].lstrip('\n')
    if not t.endswith('\n'):
        t += '\n'
    print('mgr: -flexwinNotifyMiniRun')
else:
    print('mgr: helper absent')

wr(MGR, t)

# ---------------- CRL ----------------
s = rd(CRL)
if '.method public notifyMiniRunWhenFloatAdd(I)V' in s:
    i = s.index('.method public notifyMiniRunWhenFloatAdd(I)V')
    j = s.index('.end method', i) + len('.end method\n\n')
    s = s[:i] + s[j:]
    wr(CRL, s)
    print('crl: -notifyMiniRunWhenFloatAdd')
else:
    print('crl: notifyMiniRunWhenFloatAdd absent')

# ---------------- FTC ----------------
s = rd(FTC)
if 'flexwinPutFloatRect' in s:
    line = '    invoke-static {p2, v2}, Lcom/android/server/wm/FlexibleTaskController;->flexwinPutFloatRect(ILandroid/os/Bundle;)V\n'
    assert s.count(line) == 1
    s = s.replace(line, '')
    i = s.index('.method private static flexwinPutFloatRect(')
    j = s.index('.end method', i) + len('.end method\n\n')
    s = s[:i] + s[j:]
    wr(FTC, s)
    print('ftc: -flexwinPutFloatRect (call + helper)')
else:
    print('ftc: absent')

print('revert done')
