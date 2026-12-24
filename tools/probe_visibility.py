# -*- coding: utf-8 -*-
"""1) 回撤 $6 上的重复 checkAndUpdateVisibility；2) 给 checkAndUpdateVisibility 挂 mode 探针。"""
import io
S6 = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView" + chr(36) + "6.smali"
FHV = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali"

# --- 1) revert $6 ---
t = io.open(S6, encoding="utf-8").read()
block = """    # 官方 realme UI 7：先按目标模式刷新悬浮球可见性（mode 2/4 显示，其余隐藏）
    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->val$newMode:I

    const/4 v2, 0x0

    invoke-static {v0, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->-$$Nest$mcheckAndUpdateVisibility(Lcom/android/server/wm/floathandle/FloatHandleView;IZ)V

"""
if block in t:
    t = t.replace(block, "")
    t = t.replace(".registers 5\n", ".registers 4\n", 1)
    io.open(S6, "w", encoding="utf-8", newline="\n").write(t)
    print("$6 reverted")
else:
    print("$6 block not found (skip)")

# --- 2) 探针 ---
s = io.open(FHV, encoding="utf-8").read()
anchor = """.method private checkAndUpdateVisibility(IZ)V
    .registers 7
"""
probe = """.method private checkAndUpdateVisibility(IZ)V
    .registers 7

    const-string v0, "LivelyPort"

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "chkvis mode="

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    move v2, p1

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I
"""
assert anchor in s, "anchor not found"
assert "chkvis mode=" not in s
s = s.replace(anchor, probe, 1)
io.open(FHV, "w", encoding="utf-8", newline="\n").write(s)
print("probe added: +23 lines")
