# -*- coding: utf-8 -*-
"""把链路 Log 打点替换成文件探针打点（FlexWinProbe.mark），逐级写 /data/system/flexwin_probe.txt"""
import io, os, sys

BASE = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
PROBE = "Lcom/android/server/wm/FlexWinProbe;->mark(Ljava/lang/String;)V"


def mark(stage, reg, blank=True):
    sep = "\n\n" if blank else "\n"
    return ('    const-string %s, "%s"%s'
            '    invoke-static {%s}, %s\n') % (reg, stage, sep, reg, PROBE)


FWS = "FlexibleWindowManagerService.smali"
FTC = "FlexibleTaskController.smali"
FC = "FloatHandleController.smali"

REPL = {
 FWS: [
  ('    .line 1009\n'
   '    const-string v3, "FlexWin"\n'
   '    const-string v4, "FlexibleWindowManagerService.systemReady: entry"\n'
   '    invoke-static {v3, v4}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n',
   '    .line 1009\n' + mark("1_FWS.systemReady", "v3", blank=False)),
  ('    invoke-virtual {v0, v1}, Lcom/android/server/wm/FlexibleTaskController;->systemReady(Z)V\n\n'
   '    .line 1020\n',
   '    invoke-virtual {v0, v1}, Lcom/android/server/wm/FlexibleTaskController;->systemReady(Z)V\n\n'
   + mark("2_FWS.afterFTC", "v2") + '\n    .line 1020\n'),
 ],
 FTC: [
  ('    const-string v5, "FlexWin"\n'
   '    const-string v6, "FlexibleTaskController.systemReady: entry"\n'
   '    invoke-static {v5, v6}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n',
   mark("3_FTC.systemReady", "v5", blank=False)),
  ('    invoke-virtual {v0, v1, v2, p0}, Lcom/android/server/wm/FloatHandleController;->init(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/FlexibleTaskController;)V\n\n'
   '    .line 2319\n',
   '    invoke-virtual {v0, v1, v2, p0}, Lcom/android/server/wm/FloatHandleController;->init(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/FlexibleTaskController;)V\n\n'
   + mark("4_FTC.afterFCinit", "v5") + '\n    .line 2319\n'),
 ],
 FC: [
  ('    .line 214\n'
   '    const-string v4, "FlexWin"\n'
   '    const-string v5, "FloatHandleController.init: entry"\n'
   '    invoke-static {v4, v5}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n',
   '    .line 214\n' + mark("5_FC.init", "v4", blank=False)),
  ('    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->updateSideBarSceneRegion(I)V\n\n'
   '    .line 244\n\n'
   '    invoke-direct {p0}, Lcom/android/server/wm/FloatHandleController;->flexwinInitLively()V\n',
   '    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->updateSideBarSceneRegion(I)V\n\n'
   + mark("6_FC.afterSidebar", "v4")
   + '\n    .line 244\n\n'
   + mark("7_FC.beforeLively", "v4")
   + '\n    invoke-direct {p0}, Lcom/android/server/wm/FloatHandleController;->flexwinInitLively()V\n'),
  ('    :try_start_fw\n'
   '    const-string v5, "FlexWin"\n\n'
   '    const-string v6, "FloatHandleController.flexwinInitLively: entry"\n\n'
   '    invoke-static {v5, v6}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n',
   '    :try_start_fw\n' + mark("8_Lively.entry", "v5")),
  ('    move-result v0\n\n'
   '    :fw_chk\n'
   '    if-eqz v0, :fw_ret\n',
   '    move-result v0\n\n'
   + mark("9_Lively.supportChecked", "v5")
   + '\n    :fw_chk\n    if-eqz v0, :fw_ret\n'),
  ('    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z\n\n'
   '    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;->getInstance()Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;\n',
   '    invoke-virtual {p0, v3}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z\n\n'
   + mark("10_Lively.fpsPolicy", "v5")
   + '\n    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;->getInstance()Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;\n'),
  ('    :fw_log\n'
   '    const-string v5, "FlexWin"\n\n'
   '    const-string v6, "FloatHandleController.flexwinInitLively: bootstrap done"\n\n'
   '    invoke-static {v5, v6}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n',
   '    :fw_log\n' + mark("11_Lively.done", "v5")),
  ('    const-string v5, "FlexWin"\n\n'
   '    new-instance v6, Ljava/lang/StringBuilder;\n\n'
   '    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V\n\n'
   '    const-string v5, "FloatHandleController.flexwinInitLively: ERROR "\n\n'
   '    invoke-virtual {v6, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n\n'
   '    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;\n\n'
   '    move-result-object v0\n\n'
   '    invoke-virtual {v6, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n\n'
   '    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n\n'
   '    move-result-object v6\n\n'
   '    const-string v5, "FlexWin"\n\n'
   '    invoke-static {v5, v6}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I\n',
   '    new-instance v6, Ljava/lang/StringBuilder;\n\n'
   '    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V\n\n'
   '    const-string v5, "12_Lively.error "\n\n'
   '    invoke-virtual {v6, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n\n'
   '    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;\n\n'
   '    move-result-object v0\n\n'
   '    invoke-virtual {v6, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n\n'
   '    invoke-virtual {v6}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n\n'
   '    move-result-object v5\n\n'
   '    invoke-static {v5}, %s\n' % PROBE),
 ],
}

total = 0
for fname, pairs in REPL.items():
    p = os.path.join(BASE, fname)
    s = io.open(p, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            print("FAIL %s : matched %d for %r" % (fname, n, old.splitlines()[1].strip()[:60]))
            sys.exit(1)
        s = s.replace(old, new)
        total += 1
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print("OK %s (%d edits)" % (fname, len(pairs)))

print("TOTAL %d edits" % total)
