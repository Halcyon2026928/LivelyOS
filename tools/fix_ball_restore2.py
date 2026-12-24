# -*- coding: utf-8 -*-
"""坞窗收起后恢复球：在 onLivelyViewStateChange 兜一层 + 探针（注意寄存器 p0/p1 = v10/v11）。"""
import os
import shutil

ROOT = r'D:\灵动窗口_5200\work\c17_smali3'
BAK = r'E:\灵动坞OS\版本备份\5200模块\源码_球显隐_第三轮_改前_20261212'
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
    shutil.copy2(p, os.path.join(BAK, os.path.basename(p)))


# ---------- 1) Manager.hideLivelyPanel 入口探针 ----------
m = rd(MGR)
old_probe = '.method public hideLivelyPanel()V\n    .registers 6\n'
new_probe = ('.method public hideLivelyPanel()V\n'
             '    .registers 6\n'
             '\n'
             '    const-string v4, "LivelyPort"\n'
             '\n'
             '    const-string v5, "FX hideLivelyPanel in"\n'
             '\n'
             '    invoke-static {v4, v5}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n')
assert m.count(old_probe) == 1, ('M probe anchor', m.count(old_probe))
bak(MGR)
m = m.replace(old_probe, new_probe)
wr(MGR, m)
print('M probe: +6 lines')

# ---------- 2) Controller.onLivelyViewStateChange ----------
c = rd(CTL)
old_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 7'
new_reg = '.method public onLivelyViewStateChange(Z)V\n    .registers 12'
assert c.count(old_reg) == 1, ('reg anchor', c.count(old_reg))

old_body = ('    .line 2112\n'
            '    new-instance v0, Ljava/util/ArrayList;')
new_body = ('    .line 2112\n'
            '    const-string v4, "LivelyPort"\n'
            '\n'
            '    new-instance v5, Ljava/lang/StringBuilder;\n'
            '\n'
            '    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V\n'
            '\n'
            '    const-string v6, "FX livelyState show="\n'
            '\n'
            '    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
            '\n'
            '    move-result-object v5\n'
            '\n'
            '    invoke-virtual {v5, p1}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;\n'
            '\n'
            '    move-result-object v5\n'
            '\n'
            '    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n'
            '\n'
            '    move-result-object v5\n'
            '\n'
            '    invoke-static {v4, v5}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n'
            '\n'
            '    if-nez p1, :cond_lively_ball_skip\n'
            '\n'
            '    iget-object v8, p0, Lcom/android/server/wm/FloatHandleController;->mFloatManager:Lcom/android/server/wm/floathandle/FloatHandleViewManager;\n'
            '\n'
            '    if-eqz v8, :cond_lively_ball_skip\n'
            '\n'
            '    invoke-virtual {v8}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getView()Landroid/view/View;\n'
            '\n'
            '    move-result-object v8\n'
            '\n'
            '    if-eqz v8, :cond_lively_ball_skip\n'
            '\n'
            '    check-cast v8, Lcom/android/server/wm/floathandle/FloatHandleView;\n'
            '\n'
            '    const/4 v9, 0x4\n'
            '\n'
            '    const-wide/16 v6, 0xc8\n'
            '\n'
            '    invoke-virtual {v8, v9, v6, v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->switchToNewMode(IJ)V\n'
            '\n'
            '    const-string v4, "LivelyPort"\n'
            '\n'
            '    const-string v5, "FX restore ball mode4"\n'
            '\n'
            '    invoke-static {v4, v5}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n'
            '\n'
            '    :cond_lively_ball_skip\n'
            '\n'
            '    new-instance v0, Ljava/util/ArrayList;')
assert c.count(old_body) == 1, ('body anchor', c.count(old_body))
bak(CTL)
c = c.replace(old_reg, new_reg).replace(old_body, new_body)
wr(CTL, c)
print('C ok: +%d lines, .registers 7->12' % (new_body.count('\n') - old_body.count('\n')))
