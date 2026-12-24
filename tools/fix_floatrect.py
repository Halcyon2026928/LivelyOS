import io

p = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleInfo.smali'
s = io.open(p, encoding='utf-8').read()

# 1) 补字段（放在 type 字段前，避免影响现有顺序）
if 'mFloatRect:Landroid/graphics/Rect;' not in s:
    anchor = '.field public type:I'
    assert s.count(anchor) == 1, s.count(anchor)
    s = s.replace(anchor, '.field private mFloatRect:Landroid/graphics/Rect;\n\n' + anchor)
    print('field added')
else:
    print('field exists')

# 2) 补 getFloatRect
if 'getFloatRect()Landroid/graphics/Rect;' not in s:
    body = """.method public getFloatRect()Landroid/graphics/Rect;
    .registers 2

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->mFloatRect:Landroid/graphics/Rect;

    return-object v0
.end method


"""
    anchor = '.method public getPackageName()Ljava/lang/String;'
    assert s.count(anchor) == 1, s.count(anchor)
    s = s.replace(anchor, body + anchor)
    print('getFloatRect added')
else:
    print('getFloatRect exists')

# 3) 补 isStaticToFlexibleOrFullScreen
if 'isStaticToFlexibleOrFullScreen()Z' not in s:
    body = """.method public isStaticToFlexibleOrFullScreen()Z
    .registers 3

    iget v0, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v1, 0x3

    if-eq v0, v1, :cond_d

    iget v0, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v1, 0x6

    if-ne v0, v1, :cond_b

    goto :goto_d

    :cond_b
    const/4 v0, 0x0

    goto :goto_e

    :cond_d
    :goto_d
    const/4 v0, 0x1

    :goto_e
    return v0
.end method


"""
    anchor = '.method public isStaticToLively()Z'
    assert s.count(anchor) == 1, s.count(anchor)
    s = s.replace(anchor, body + anchor)
    print('isStaticToFlexibleOrFullScreen added')
else:
    print('isStaticToFlexibleOrFullScreen exists')

io.open(p, 'w', encoding='utf-8').write(s)
print('written')
