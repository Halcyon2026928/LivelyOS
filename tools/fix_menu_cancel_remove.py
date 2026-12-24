# -*- coding: utf-8 -*-
"""取消运行(0xc040271) 直接走条目移除：FloatHandleController.removeFloatHandle(taskId, true, 2)
   —— isNeedAnim=true 让条目带移除动画并触发面板重排补位
   为腾出连续寄存器，方法 .registers 9 -> 11（body 其余不动）"""
import io

P = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView.smali"
s = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in s else "\n"
CLS = "Lcom/android/server/wm/floathandle/LivelyFloatHandleView;"

SIG = ".method public onItemClick(Landroid/widget/AdapterView;Landroid/view/View;IJ)V"
i = s.find(SIG)
assert i > 0
seg_end = s.find(".end method", i)
seg = s[i:seg_end]

# ① 扩寄存器
old_reg = "    .registers 9" + NL
assert seg.count(old_reg) == 1
seg = seg.replace(old_reg, "    .registers 11" + NL, 1)

# ② 271 分支：onChangeStateClick -> removeFloatHandle(taskId, true, 2)
old_call = NL.join([
    "    .line 637",
    "    iget-object v1, p0, " + CLS + "->mViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;",
    "",
    "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
    "",
    "    invoke-virtual {v1, v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->onChangeStateClick(I)Z",
])
new_call = NL.join([
    "    .line 637",
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v1",
    "",
    "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
    "",
    "    const/4 v3, 0x1",
    "",
    "    const/4 v4, 0x2",
    "",
    "    invoke-virtual {v1, v2, v3, v4}, Lcom/android/server/wm/FloatHandleController;->removeFloatHandle(IZI)V",
])
print("271 分支命中:", seg.count(old_call))
assert seg.count(old_call) == 1
seg = seg.replace(old_call, new_call, 1)

s = s[:i] + seg + s[seg_end:]
io.open(P, "w", encoding="utf-8", newline="").write(s)
print("完成：271 -> removeFloatHandle(taskId, true, 2)")