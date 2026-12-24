# -*- coding: utf-8 -*-
"""按官方 realme UI 7 修正点球分支方向：
   官方: livelySize == 0 -> 走默认路径(自由小窗)；livelySize != 0 -> 展开 lively 面板。
   C17 原版反了(if-nez)。"""
import io
P = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali"
txt = io.open(P, encoding="utf-8").read()
old = """    invoke-virtual {v4}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I

    move-result v4

    if-nez v4, :cond_lively_tap_end
"""
new = """    invoke-virtual {v4}, Lcom/android/server/wm/FloatHandleController;->getLivelySize()I

    move-result v4

    # 官方语义：livelySize==0 说明没有待展开的 lively 项 -> 走默认自由小窗
    if-eqz v4, :cond_lively_tap_end
"""
assert txt.count(old) == 1, f"匹配数={txt.count(old)}"
txt = txt.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(txt)
print("patched ok")
