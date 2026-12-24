# -*- coding: utf-8 -*-
"""按官方映射只改调用名：
   0xc040271（取消运行）: onClose -> onChangeStateClick
   0xc040270（关闭）    : 空分支 -> onClose
   方法体其余不动，不加新结构"""
import io

P = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView.smali"
s = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in s else "\n"
CLS = "Lcom/android/server/wm/floathandle/LivelyFloatHandleView;"
VM = "Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;"

# ① 取消运行：271 分支里的 onClose 改成 onChangeStateClick
old1 = NL.join([
    "    :cond_20",
    "    invoke-virtual {p0}, " + CLS + "->getContext()Landroid/content/Context;",
    "",
    "    move-result-object v1",
    "",
    "    const v2, 0xc040271",
    "",
    "    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyUi;->s(I)Ljava/lang/String;",
    "",
    "    move-result-object v1",
    "",
    "    invoke-virtual {v1, v0}, Ljava/lang/Object;->equals(Ljava/lang/Object;)Z",
    "",
    "    move-result v1",
    "",
    "    if-eqz v1, :cond_39",
    "",
    "    .line 637",
    "    iget-object v1, p0, " + CLS + "->mViewManager:" + VM,
    "",
    "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
    "",
    "    invoke-virtual {v1, v2}, " + VM + "->onClose(I)Z",
])
new1 = old1.replace("->onClose(I)Z", "->onChangeStateClick(I)Z")
print("① 271 分支命中:", s.count(old1))
assert s.count(old1) == 1
s = s.replace(old1, new1, 1)

# ② 关闭：270 分支补 onClose
old2 = NL.join([
    "    move-result v1",
    "",
    "    if-eqz v1, :cond_7d",
    "",
    "    goto :goto_7d",
])
new2 = NL.join([
    "    move-result v1",
    "",
    "    if-eqz v1, :cond_7d",
    "",
    "    .line 643",
    "    iget-object v1, p0, " + CLS + "->mViewManager:" + VM,
    "",
    "    iget v2, p0, " + CLS + "->mLastSelectTaskId:I",
    "",
    "    invoke-virtual {v1, v2}, " + VM + "->onClose(I)Z",
    "",
    "    goto :goto_7d",
])
print("② 270 分支命中:", s.count(old2))
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)

io.open(P, "w", encoding="utf-8", newline="").write(s)
print("改动完成：① 改 1 行（换方法名）；② 补 3 行调用")