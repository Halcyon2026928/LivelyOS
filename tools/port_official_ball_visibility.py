# -*- coding: utf-8 -*-
"""按官方 realme UI 7：switchToNewMode 动画结束时先 checkAndUpdateVisibility(toMode,false)，
   再 setCurrentMode(toMode)。C17 缺这一步，导致球切到 mode1 不隐藏。"""
import io
P = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView$6.smali"
txt = io.open(P, encoding="utf-8").read()
old = """    .line 1391
    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->val$newMode:I

    invoke-virtual {v0, v1}, Lcom/android/server/wm/floathandle/FloatHandleView;->setCurrentMode(I)V
"""
new = """    .line 1391
    # 官方 realme UI 7：先按目标模式刷新悬浮球可见性（mode 2/4 显示，其余隐藏）
    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->val$newMode:I

    const/4 v2, 0x0

    invoke-static {v0, v1, v2}, Lcom/android/server/wm/floathandle/FloatHandleView;->-$$Nest$mcheckAndUpdateVisibility(Lcom/android/server/wm/floathandle/FloatHandleView;IZ)V

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->this$0:Lcom/android/server/wm/floathandle/FloatHandleView;

    iget v1, p0, Lcom/android/server/wm/floathandle/FloatHandleView$6;->val$newMode:I

    invoke-virtual {v0, v1}, Lcom/android/server/wm/floathandle/FloatHandleView;->setCurrentMode(I)V
"""
assert txt.count(old) == 1, f"匹配数={txt.count(old)}"
txt = txt.replace(old, new)
txt = txt.replace(".registers 4\n", ".registers 5\n", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(txt)
print("patched: +8 lines")
