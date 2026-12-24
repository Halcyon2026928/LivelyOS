# -*- coding: utf-8 -*-
import io, re, os

BASE = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle'
FHV = os.path.join(BASE, 'FloatHandleView.smali')
UIH = os.path.join(BASE, 'FloatHandleView$UiHandler.smali')

def read(p):
    with io.open(p, 'r', encoding='utf-8', newline='') as f:
        return f.read()

def write(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)

# ---------- 1. postDelayMsgToHalfHiddenState 入口探针 ----------
s = read(FHV)
if 'hhpost flag=' in s:
    print('hhpost probe exists, skip')
else:
    head = ('.method public postDelayMsgToHalfHiddenState(J)V\n'
            '    .registers 6\n')
    assert head in s, 'postDelay header not found'
    probe = ('.method public postDelayMsgToHalfHiddenState(J)V\n'
             '    .registers 10\n'
             '\n'
             '    const-string v0, "LivelyPort"\n'
             '\n'
             '    new-instance v1, Ljava/lang/StringBuilder;\n'
             '\n'
             '    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V\n'
             '\n'
             '    const-string v2, "hhpost flag="\n'
             '\n'
             '    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
             '\n'
             '    move-result-object v1\n'
             '\n'
             '    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleView;->getLaunchFlag()I\n'
             '\n'
             '    move-result v2\n'
             '\n'
             '    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;\n'
             '\n'
             '    move-result-object v1\n'
             '\n'
             '    const-string v2, " size="\n'
             '\n'
             '    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
             '\n'
             '    move-result-object v1\n'
             '\n'
             '    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleView;->getFloatHandleInfoList()Ljava/util/List;\n'
             '\n'
             '    move-result-object v2\n'
             '\n'
             '    invoke-interface {v2}, Ljava/util/List;->size()I\n'
             '\n'
             '    move-result v2\n'
             '\n'
             '    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;\n'
             '\n'
             '    move-result-object v1\n'
             '\n'
             '    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n'
             '\n'
             '    move-result-object v1\n'
             '\n'
             '    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n'
             '\n')
    s = s.replace(head, probe, 1)
    write(FHV, s)
    print('hhpost probe added')

# ---------- 2. UiHandler.handleMessage 入口探针 ----------
u = read(UIH)
if 'uiwhat=' in u:
    print('uiwhat probe exists, skip')
else:
    head2 = ('.method public handleMessage(Landroid/os/Message;)V\n'
             '    .registers 5\n')
    assert head2 in u, 'handleMessage header not found'
    probe2 = ('.method public handleMessage(Landroid/os/Message;)V\n'
              '    .registers 8\n'
              '\n'
              '    const-string v5, "LivelyPort"\n'
              '\n'
              '    new-instance v6, Ljava/lang/StringBuilder;\n'
              '\n'
              '    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V\n'
              '\n'
              '    const-string v7, "uiwhat="\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    iget v7, p1, Landroid/os/Message;->what:I\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    const-string v7, " cm="\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    iget-object v7, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;\n'
              '\n'
              '    invoke-virtual {v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->getCurrentMode()I\n'
              '\n'
              '    move-result v7\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    const-string v7, " cg="\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    iget-object v7, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;\n'
              '\n'
              '    invoke-virtual {v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->getChangingToNextMode()I\n'
              '\n'
              '    move-result v7\n'
              '\n'
              '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n'
              '\n'
              '    move-result-object v6\n'
              '\n'
              '    invoke-static {v5, v6}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I\n'
              '\n')
    u = u.replace(head2, probe2, 1)
    write(UIH, u)
    print('uiwhat probe added')
