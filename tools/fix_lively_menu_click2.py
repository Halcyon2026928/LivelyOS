# -*- coding: utf-8 -*-
"""v2：干净重写 LivelyFloatHandleView.onItemClick 五个分支（标号唯一）"""
import io

P = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView.smali"
s = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in s else "\n"
SIG = ".method public onItemClick(Landroid/widget/AdapterView;Landroid/view/View;IJ)V"
i = s.find(SIG)
j = s.find(".end method", i)
assert i > 0 and j > i
CLS = "Lcom/android/server/wm/floathandle/LivelyFloatHandleView;"
VM = "Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;"

L = []
L.append("    .line 633")
L.append('    .local p1, "parent":Landroid/widget/AdapterView;, "Landroid/widget/AdapterView<*>;"')
L.append("    iget-object v0, p0, " + CLS + "->mPopupListItems:Ljava/util/ArrayList;")
L.append("    invoke-virtual {v0, p3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;")
L.append("    move-result-object v0")
L.append("    check-cast v0, Lcom/oplus/widget/popupwindow/PopupListItem;")
L.append("    invoke-virtual {v0}, Lcom/oplus/widget/popupwindow/PopupListItem;->getTitle()Ljava/lang/String;")
L.append("    move-result-object v0")
L.append("    .line 634")
L.append('    .local v0, "title":Ljava/lang/String;')
L.append('    const-string v1, "\\u540e\\u53f0\\u8fd0\\u884c"')
L.append("    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z")
L.append("    move-result v1")
L.append("    if-eqz v1, :lv_menu_1")
L.append("    iget-object v1, p0, " + CLS + "->mViewManager:" + VM)
L.append("    iget v2, p0, " + CLS + "->mLastSelectTaskId:I")
L.append("    invoke-virtual {v1, v2}, " + VM + "->onChangeStateClick(I)Z")
L.append("    goto :goto_lv_menu_end")

plan = [
    ("lv_menu_1", 0xC040277, "onChangeStateClick(I)", "lv_menu_2"),
    ("lv_menu_2", 0xC040271, "onChangeStateClick(I)", "lv_menu_3"),
    ("lv_menu_3", 0xC040272, "onAudioSelect(I)", "lv_menu_4"),
    ("lv_menu_4", 0xC040274, "onAudioSelect(I)", "lv_menu_5"),
    ("lv_menu_5", 0xC040270, "onClose(I)", "lv_menu_end"),
]
for lab, resid, meth, nxt in plan:
    L.append("    :" + lab)
    L.append("    const v2, 0x%x" % resid)
    L.append("    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyUi;->s(I)Ljava/lang/String;")
    L.append("    move-result-object v1")
    L.append("    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z")
    L.append("    move-result v1")
    L.append("    if-eqz v1, :" + nxt)
    L.append("    iget-object v1, p0, " + CLS + "->mViewManager:" + VM)
    L.append("    iget v2, p0, " + CLS + "->mLastSelectTaskId:I")
    L.append("    invoke-virtual {v1, v2}, " + VM + "->" + meth + "Z")
    L.append("    goto :goto_lv_menu_end")

L.append("    :lv_menu_end")
L.append("    :goto_lv_menu_end")
L.append("    iget-object v1, p0, " + CLS + "->mOplusPopupListWindow:Lcom/oplus/widget/popupwindow/OplusPopupListWindow;")
L.append("    if-eqz v1, :lv_menu_ret")
L.append("    iget-object v1, p0, " + CLS + "->mOplusPopupListWindow:Lcom/oplus/widget/popupwindow/OplusPopupListWindow;")
L.append("    invoke-virtual {v1}, Lcom/oplus/widget/popupwindow/OplusPopupListWindow;->dismiss()V")
L.append("    :lv_menu_ret")
L.append("    return-void")
L.append("")

s = s[:i] + SIG + NL + NL.join(L) + s[j:]
io.open(P, "w", encoding="utf-8", newline="").write(s)
print("重写完成，代码行数:", len(L))
c = io.open(P, encoding="utf-8").read()
import re
labs = re.findall(r"^    :(\S+)$", c[c.find(SIG):c.find(SIG) + 6000], re.M)
print("标号:", labs)