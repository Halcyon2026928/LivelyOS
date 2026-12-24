# -*- coding: utf-8 -*-
import io, os

BASE = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle'
UIH = os.path.join(BASE, 'FloatHandleView' + chr(36) + 'UiHandler.smali')

with io.open(UIH, 'r', encoding='utf-8', newline='') as f:
    u = f.read()

if 'uiwhat=' in u:
    print('uiwhat probe exists, skip')
    raise SystemExit

nl = '\r\n'
head2 = ('.method public handleMessage(Landroid/os/Message;)V' + nl +
         '    .registers 5' + nl)
assert head2 in u, 'header not found'

body = [
 '    const-string v5, "LivelyPort"',
 '',
 '    new-instance v6, Ljava/lang/StringBuilder;',
 '',
 '    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V',
 '',
 '    const-string v7, "uiwhat="',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    iget v7, p1, Landroid/os/Message;->what:I',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    const-string v7, " cm="',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    iget-object v7, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;',
 '',
 '    invoke-virtual {v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->getCurrentMode()I',
 '',
 '    move-result v7',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    const-string v7, " cg="',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    iget-object v7, p0, Lcom/android/server/wm/floathandle/FloatHandleView$UiHandler;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;',
 '',
 '    invoke-virtual {v7}, Lcom/android/server/wm/floathandle/FloatHandleView;->getChangingToNextMode()I',
 '',
 '    move-result v7',
 '',
 '    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;',
 '',
 '    move-result-object v6',
 '',
 '    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;',
 '',
 '    move-result-object v6',
 '',
 '    invoke-static {v5, v6}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I',
 '',
]
new_head = ('.method public handleMessage(Landroid/os/Message;)V' + nl +
            '    .registers 8' + nl + nl + nl.join(body) + nl)
u = u.replace(head2, new_head, 1)
with io.open(UIH, 'w', encoding='utf-8', newline='') as f:
    f.write(u)
print('uiwhat probe added')
