# -*- coding: utf-8 -*-
"""修复灵动窗口标题栏菜单：按 A16 官方 LivelyFloatHandleView.onItemClick 的五分支映射重写
   官方：0xc040277→onChangeStateClick, 0xc040271→onChangeStateClick,
        0xc040272→onAudioSelect, 0xc040274→onAudioSelect, 0xc040270→onClose
   我们错在：271 走了 onClose、270 空转、缺 277 →「取消运行」「关闭」都不对"""
import io

P = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView.smali"
s = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in s else "\n"

SIG = ".method public onItemClick(Landroid/widget/AdapterView;Landroid/view/View;IJ)V"
i = s.find(SIG)
assert i > 0
j = s.find(".end method", i)
assert j > i

CLS = "Lcom/android/server/wm/floathandle/LivelyFloatHandleView;"


def branch(resid, nextlabel, call, ret="Z"):
    return [
        "    :" + nextlabel if False else None,
    ]


def cond(resid, nextlabel, method):
    return [
        "    const v2, 0x%x" % resid,
        "",
        "    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyUi;->s(I)Ljava/lang/String;",
        "",
        "    move-result-object v1",
        "",
        "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
        "",
        "    move-result v1",
        "",
        "    if-eqz v1, :" + nextlabel,
        "",
        "    iget-object v1, p0, " + CLS + "->mViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;",
        "",
        "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
        "",
        "    invoke-virtual {v1, v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->" + method + "Z",
        "",
        "    goto :goto_lv_menu_end",
        "",
        "    :" + nextlabel.replace("cond_lv_", "lv_") if False else None,
    ]


body = [
    "    .line 633",
    '    .local p1, "parent":Landroid/widget/AdapterView;, "Landroid/widget/AdapterView<*>;"',
    "",
    "    iget-object v0, p0, " + CLS + "->mPopupListItems:Ljava/util/ArrayList;",
    "",
    "    invoke-virtual {v0, p3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;",
    "",
    "    move-result-object v0",
    "",
    "    check-cast v0, Lcom/oplus/widget/popupwindow/PopupListItem;",
    "",
    "    invoke-virtual {v0}, Lcom/oplus/widget/popupwindow/PopupListItem;->getTitle()Ljava/lang/String;",
    "",
    "    move-result-object v0",
    "",
    "    .line 634",
    '    .local v0, "title":Ljava/lang/String;',
    "    const-string v1, \"\\u540e\\u53f0\\u8fd0\\u884c\"",
    "",
    "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
    "",
    "    move-result v1",
    "",
    "    if-eqz v1, :cond_lv_277",
    "",
    "    iget-object v1, p0, " + CLS + "->mViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;",
    "",
    "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
    "",
    "    invoke-virtual {v1, v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->onChangeStateClick(I)Z",
    "",
    "    goto :goto_lv_menu_end",
    "",
]

for resid, nextlabel, method in [
    (0xC040277, "cond_lv_271", "onChangeStateClick(I)"),
    (0xC040271, "cond_lv_272", "onChangeStateClick(I)"),
    (0xC040272, "cond_lv_274", "onAudioSelect(I)"),
    (0xC040274, "cond_lv_270", "onAudioSelect(I)"),
    (0xC040270, "cond_lv_end", "onClose(I)"),
]:
    body += [
        "    :" + nextlabel.replace("cond_lv_", "cond_lv_") if False else "",
    ] if False else []
    body += [
        "    :" + nextlabel,
        "",
        "    const v2, 0x%x" % resid,
        "",
        "    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyUi;->s(I)Ljava/lang/String;",
        "",
        "    move-result-object v1",
        "",
        "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
        "",
        "    move-result v1",
        "",
        "    if-eqz v1, :" + ("cond_lv_end" if resid == 0xC040270 else nextlabel.replace("cond_lv_", "cond_lv_").replace("cond_lv_27", "cond_lv_")),
        "",
    ]

# 上面拼装过于绕，直接手写完整分支，保证标号正确
body = ["    .line 633",
        '    .local p1, "parent":Landroid/widget/AdapterView;, "Landroid/widget/AdapterView<*>;"',
        "",
        "    iget-object v0, p0, " + CLS + "->mPopupListItems:Ljava/util/ArrayList;",
        "    invoke-virtual {v0, p3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;",
        "    move-result-object v0",
        "    check-cast v0, Lcom/oplus/widget/popupwindow/PopupListItem;",
        "    invoke-virtual {v0}, Lcom/oplus/widget/popupwindow/PopupListItem;->getTitle()Ljava/lang/String;",
        "    move-result-object v0",
        "    .line 634",
        '    .local v0, "title":Ljava/lang/String;',
        '    const-string v1, "\\u540e\\u53f0\\u8fd0\\u884c"',
        "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
        "    move-result v1",
        "    if-eqz v1, :cond_lv_277",
        "    iget-object v1, p0, " + CLS + "->mViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;",
        "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
        "    invoke-virtual {v1, v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->onChangeStateClick(I)Z",
        "    goto :goto_lv_menu_end",
        ""]

branches = [
    (0xC040277, "cond_lv_271", "onChangeStateClick(I)"),
    (0xC040271, "cond_lv_272", "onChangeStateClick(I)"),
    (0xC040272, "cond_lv_274", "onAudioSelect(I)"),
    (0xC040274, "cond_lv_270", "onAudioSelect(I)"),
    (0xC040270, "cond_lv_end", "onClose(I)"),
]
for resid, lab, meth in branches:
    body += [
        "    :" + lab,
        "    const v2, 0x%x" % resid,
        "    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyUi;->s(I)Ljava/lang/String;",
        "    move-result-object v1",
        "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
        "    move-result v1",
        "    if-eqz v1, :" + ("cond_lv_end" if resid == 0xC040270 else branches[[b[0] for b in branches].index(resid) + 1][1]),
        "    iget-object v1, p0, " + CLS + "->mViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;",
        "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
        "    invoke-virtual {v1, v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->" + meth + "Z",
        "    goto :goto_lv_menu_end",
        ""]

body += [
    "    :cond_lv_end",
    "    :goto_lv_menu_end",
    "    iget-object v1, p0, " + CLS + "->mOplusPopupListWindow:Lcom/oplus/widget/popupwindow/OplusPopupListWindow;",
    "    if-eqz v1, :cond_lv_ret",
    "    iget-object v1, p0, " + CLS + "->mOplusPopupListWindow:Lcom/oplus/widget/popupwindow/OplusPopupListWindow;",
    "    invoke-virtual {v1}, Lcom/oplus/widget/popupwindow/OplusPopupListWindow;->dismiss()V",
    "    :cond_lv_ret",
    "    return-void",
    "",
]
newbody = NL.join(body)
s = s[:i] + SIG + NL + newbody + s[j:]
io.open(P, "w", encoding="utf-8", newline="").write(s)
print("已重写 onItemClick，行数:", len(body))
c = io.open(P, encoding="utf-8").read()
for k in ["0xc040277", "0xc040271", "0xc040272", "0xc040274", "0xc040270"]:
    print(k, "出现", c.count(k))