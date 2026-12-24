# -*- utf-8 -*-
"""照 5200 官方补两处：FloatHandleViewManager.getFloatHandleViewPoint() +
FlexibleTaskController.notifySystemEvent 的 event==1009 / flexibleFloatRect。"""
import io, os, sys

MGR = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali"
CRL = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FlexibleTaskController.smali"

POINT = """.method public getFloatHandleViewPoint()Landroid/graphics/Point;
    .registers 5

    .line 629
    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mTarget:Lcom/android/server/wm/floathandle/IView;

    if-eqz v0, :cond_18

    .line 630
    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mTarget:Lcom/android/server/wm/floathandle/IView;

    check-cast v0, Lcom/android/server/wm/floathandle/FloatHandleView;

    invoke-virtual {v0}, Lcom/android/server/wm/floathandle/FloatHandleView;->getWindowParams()Landroid/view/WindowManager$LayoutParams;

    move-result-object v0

    .line 631
    .local v0, "layoutParams":Landroid/view/WindowManager$LayoutParams;
    if-eqz v0, :cond_18

    .line 632
    new-instance v1, Landroid/graphics/Point;

    iget v2, v0, Landroid/view/WindowManager$LayoutParams;->x:I

    iget v3, v0, Landroid/view/WindowManager$LayoutParams;->y:I

    invoke-direct {v1, v2, v3}, Landroid/graphics/Point;-><init>(II)V

    return-object v1

    .line 635
    .end local v0    # "layoutParams":Landroid/view/WindowManager$LayoutParams;
    :cond_18
    const/4 v0, 0x0

    return-object v0
.end method

"""

HELPER = """
.method private static flexwinPutFloatRect(ILandroid/os/Bundle;)V
    .registers 14
    .param p0, "event"    # I
    .param p1, "bundle"    # Landroid/os/Bundle;

    const/16 v0, 0x3f1

    if-ne p0, v0, :cond_end

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v0

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getFloatManager()Lcom/android/server/wm/floathandle/FloatHandleViewManager;

    move-result-object v1

    invoke-virtual {v1}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->getFloatHandleViewPoint()Landroid/graphics/Point;

    move-result-object v2

    if-eqz v2, :cond_end

    iget v3, v2, Landroid/graphics/Point;->y:I

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getContainerHeight()I

    move-result v4

    add-int/2addr v4, v3

    iget v5, v2, Landroid/graphics/Point;->x:I

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getScreenWidth()I

    move-result v6

    div-int/lit8 v6, v6, 0x2

    if-ge v5, v6, :cond_right

    const/4 v7, 0x0

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getHandleViewContainerWidth()I

    move-result v8

    div-int/lit8 v8, v8, 0x2

    goto :cond_build

    :cond_right
    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getScreenWidth()I

    move-result v6

    invoke-virtual {v0}, Lcom/android/server/wm/FloatHandleController;->getHandleViewContainerWidth()I

    move-result v10

    div-int/lit8 v10, v10, 0x2

    sub-int v7, v6, v10

    move v8, v6

    :cond_build
    new-instance v9, Landroid/graphics/Rect;

    invoke-direct {v9, v7, v3, v8, v4}, Landroid/graphics/Rect;-><init>(IIII)V

    const-string v11, "flexibleFloatRect"

    invoke-virtual {p1, v11, v9}, Landroid/os/Bundle;->putParcelable(Ljava/lang/String;Landroid/os/Parcelable;)V

    :cond_end
    return-void
.end method
"""

CALL = """    invoke-static {p2, v2}, Lcom/android/server/wm/FlexibleTaskController;->flexwinPutFloatRect(ILandroid/os/Bundle;)V
"""

def rd(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()

def wr(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

# 1) manager getter
s = rd(MGR)
if "getFloatHandleViewPoint" in s:
    print("manager: already patched")
else:
    anchor = ".method public getLivelyRadius()I"
    assert anchor in s, "anchor missing in manager"
    s = s.replace(anchor, POINT + anchor, 1)
    wr(MGR, s)
    print("manager: +%d lines" % POINT.count("\n"))

# 2) controller helper + call
s = rd(CRL)
if "flexwinPutFloatRect" in s:
    print("controller: already patched")
else:
    anchor = '    .line 15372\n    const-string v4, "androidx.flexible.floatPoint"'
    assert anchor in s, "floatPoint anchor missing"
    s = s.replace(anchor, CALL + anchor, 1)
    # 插到 notifySystemEvent 的 .end method 之后
    start = s.index(".method public notifySystemEvent(Lcom/android/server/wm/Task;I)V")
    endm = s.index(".end method", start) + len(".end method\n")
    s = s[:endm] + HELPER + s[endm:]
    wr(CRL, s)
    print("controller: +%d lines (call 1 + helper %d)" % (1 + HELPER.count("\n"), HELPER.count("\n")))
print("done")
