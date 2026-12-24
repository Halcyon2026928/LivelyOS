import io
p = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView$MySurfaceView.smali"
lines = io.open(p, encoding="utf-8").read().splitlines(True)
start = next(i for i, l in enumerate(lines) if l.strip() == ":clip_calc")
end = next(i for i, l in enumerate(lines[start:], start) if l.strip() == ":clear_done")
new = '''    :clip_calc
    # 裁剪上限取卡片列表可视底边（图标名称在该处消失），与裁剪顶取较大值，保证矩形不倒置
    const-class v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleView;

    const-string v1, "mRecyclerView"

    invoke-virtual {v0, v1}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;

    move-result-object v0

    const/4 v10, 0x1

    invoke-virtual {v0, v10}, Ljava/lang/reflect/Field;->setAccessible(Z)V

    iget-object v1, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleView$MySurfaceView;->this$0:Lcom/android/server/wm/floathandle/LivelyFloatHandleView;

    invoke-virtual {v0, v1}, Ljava/lang/reflect/Field;->get(Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    if-nez v0, :clear_done

    new-instance v1, Landroid/graphics/Rect;

    invoke-direct {v1}, Landroid/graphics/Rect;-><init>()V

    check-cast v0, Landroid/view/View;

    invoke-virtual {v0, v1}, Landroid/view/View;->getBoundsOnScreen(Landroid/graphics/Rect;)V

    iget v2, v1, Landroid/graphics/Rect;->bottom:I

    iget-object v3, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleView$MySurfaceView;->mSurfaceRect:Landroid/graphics/Rect;

    iget v4, v3, Landroid/graphics/Rect;->top:I

    sub-int/2addr v2, v4

    iget-object v3, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleView$MySurfaceView;->mResultViewRect:Landroid/graphics/Rect;

    iget v5, v3, Landroid/graphics/Rect;->top:I

    if-lt v2, v5, :clip_bottom_ok

    move v2, v5

    :clip_bottom_ok
    iget v4, v3, Landroid/graphics/Rect;->bottom:I

    if-ge v2, v4, :clear_done

    iput v2, v3, Landroid/graphics/Rect;->bottom:I

    :clear_done
'''
del lines[start:end + 1]
lines[start:start] = [new]
io.open(p, "w", encoding="utf-8", newline="\n").write("".join(lines))
print("replaced lines", start + 1, "-", end + 1, "->", new.count("\n"))
