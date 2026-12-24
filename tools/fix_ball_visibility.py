# -*- coding: utf-8 -*-
"""球显隐：坞窗打开时球保持 mode1（隐藏），坞窗收起时球恢复半隐 mode4。"""
import os
import shutil

ROOT = r'D:\灵动窗口_5200\work\c17_smali3'
BAK = r'E:\灵动用OS_备份占位'  # placeholder, replaced below
BAK = r'E:\灵动坞OS\版本备份\5200模块\源码_球显隐_改前_20261212'

UI = os.path.join(ROOT, r'com\android\server\wm\floathandle\FloatHandleView$UiHandler.smali')
CTL = os.path.join(ROOT, r'com\android\server\wm\FloatHandleController.smali')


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


# ---------------- A ----------------
s = rd(UI)
nl = '\r\n' if '\r\n' in s else '\n'
old_a = (':pswitch_6b' + nl +
         '    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;')
new_a = (':pswitch_6b' + nl +
         '    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;' + nl +
         '    move-result-object v3' + nl +
         '    if-eqz v3, :cond_lively_ball_show' + nl +
         '    invoke-virtual {v3}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I' + nl +
         '    move-result v4' + nl +
         '    if-lez v4, :cond_lively_ball_show' + nl +
         '    goto :goto_71' + nl +
         '    :cond_lively_ball_show' + nl +
         '    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;')
assert s.count(old_a) == 1, ('A anchor', s.count(old_a))
bak(UI)
s = s.replace(old_a, new_a)
wr(UI, s)
print('A ok: +%d lines' % (new_a.count(nl) - old_a.count(nl)))

# ---------------- B ----------------
c = rd(CTL)
old_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 7'
new_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 10'
assert c.count(old_reg) == 1, ('B reg anchor', c.count(old_reg))

old_b = ('    :cond_3c\n'
         '    return-void\n'
         '\n'
         '    .line 2120\n'
         '    :catchall_3d')
new_b = ('    :cond_3c\n'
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
assert c.count(old_b) == 1, ('B body anchor', c.count(old_b))
bak(CTL)
c = c.replace(old_reg, new_reg).replace(old_b, new_b)
wr(CTL, c)
print('B ok: +%d lines, .registers 7->10' % (new_b.count('\n') - old_b.count('\n')))
