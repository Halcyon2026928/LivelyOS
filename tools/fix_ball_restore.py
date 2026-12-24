# -*- coding: utf-8 -*-
"""回撤 B（Controller），在 Manager.hideLivelyPanel 恢复球。"""
import os
import shutil

ROOT = r'D:\灵动窗口_5200\work\c17_smali3'
BAK = r'E:\灵动坞OS\版本备份\5200模块\源码_球显隐_第二轮_改前_20261212'
CTL = os.path.join(ROOT, r'com\android\server\wm\FloatHandleController.smali')
MGR = os.path.join(ROOT, r'com\android\server\wm\floathandle\FloatHandleViewManager.smali')


def rd(p):
    with open(p, 'rb') as f:
        return f.read().decode('utf-8')


def wr(p, s):
    with open(p, 'wb') as f:
        f.write(s.encode('utf-8'))


def bak(p):
    os.makedirs(BAK, exist_ok=True)
    d = os.path.join(BAK, os.path.basename(p))
    shutil.copy2(p, d)
    print('backup ->', d)


# ---------- 1) 回撤 B ----------
c = rd(CTL)
old_b = ('    :cond_3c\n'
         '    if-eqz p1, :cond_lively_ball_done\n'
         '    iget-object v4, p0, Lcom/android/server/wm/FloatHandleController;->mFloatManager:Lcom/android/server/wm/floathandle/FloatHandleViewManager;\n'
         '    if-eqz v4, :cond_lively_ball_done\n'
         '    invoke-virtual {v4}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getView()Landroid/view/View;\n'
         '    move-result-object v4\n'
         '    if-eqz v4, :cond_lively_ball_done\n'
         '    check-cast v4, Lcom/android/server/wm/floathandle/FloatHandleView;\n'
         '    const/4 v5, 0x4\n'
         '    const-wide/16 v6, 0xc8\n'
         '    invoke-virtual {v4, v5, v6, v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->switchToNewMode(IJ)V\n'
         '    :cond_lively_ball_done\n'
         '    return-void\n'
         '\n'
         '    .line 2120\n'
         '    :catchall_3d')
new_b = ('    :cond_3c\n'
         '    return-void\n'
         '\n'
         '    .line 2120\n'
         '    :catchall_3d')
assert c.count(old_b) == 1, 'B revert anchor %d' % c.count(old_b)
c = c.replace(old_b, new_b)
old_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 10'
new_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 7'
assert c.count(old_reg) == 1, 'B reg revert %d' % c.count(old_reg)
c = c.replace(old_reg, new_reg)
bak(CTL)
wr(CTL, c)
print('B reverted: -11 lines, .registers 10->7')

# ---------- 2) Manager.hideLivelyPanel 恢复球 ----------
m = rd(MGR)
old_m = ('.method public hideLivelyPanel()V\n'
         '\n'
         '    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V\n'
         '\n'
         '    .registers 1\n'
         '\n'
         '    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;\n'
         '\n'
         '    if-eqz v0, :cond_end\n'
         '\n'
         '    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->hideView()V\n'
         '\n'
         '    :cond_end\n'
         '    return-void\n'
         '.end method')
new_m = ('.method public hideLivelyPanel()V\n'
         '    .registers 6\n'
         '\n'
         '    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V\n'
         '\n'
         '    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;\n'
         '\n'
         '    if-eqz v0, :cond_end\n'
         '\n'
         '    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->hideView()V\n'
         '\n'
         '    :cond_end\n'
         '    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getView()Landroid/view/View;\n'
         '\n'
         '    move-result-object v1\n'
         '\n'
         '    if-eqz v1, :cond_lively_ball_done\n'
         '\n'
         '    check-cast v1, Lcom/android/server/wm/floathandle/FloatHandleView;\n'
         '\n'
         '    const/4 v2, 0x4\n'
         '\n'
         '    const-wide/16 v3, 0xc8\n'
         '\n'
         '    invoke-virtual {v1, v2, v3, v4}, Lcom/android/server/wm/floathandle/FloatHandleView;->switchToNewMode(IJ)V\n'
         '\n'
         '    :cond_lively_ball_done\n'
         '    return-void\n'
         '.end method')
assert m.count(old_m) == 1, 'M anchor %d' % m.count(old_m)
bak(MGR)
m = m.replace(old_m, new_m)
wr(MGR, m)
print('C ok: +%d lines, .registers 1->6 (repositioned)' % (new_m.count('\n') - old_m.count('\n')))
