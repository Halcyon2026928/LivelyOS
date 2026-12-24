# -*- coding: utf-8 -*-
"""修正点球 lively 门控：数量必须 ==1 才继续（原来是 >0 就退出，方向反了）。"""
import io
P = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali"
txt = io.open(P, encoding="utf-8").read()
old = """    # C17 官方语义：最小化(type=0) 的球点击走默认全屏恢复，不进 lively
    if-gtz v3, :cond_lively_tap_end
"""
new = """    # C17 官方语义：仅单球(list.size==1)才可能进 lively；多球/空列表走默认恢复
    const/4 v4, 0x1
    if-ne v3, v4, :cond_lively_tap_end
"""
assert old in txt, "门控未找到"
txt = txt.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(txt)
print("patched: -1 line, +2 lines")
