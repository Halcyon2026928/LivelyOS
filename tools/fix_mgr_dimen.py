import io

p = r'work\audit_lively4\com\android\server\wm\floathandle\LivelyFloatHandleViewManager.smali'
s = io.open(p, encoding='utf-8').read()

old1 = """    iget-object v0, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-virtual {v0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v0

    const v1, 0xc050164

    invoke-virtual {v0, v1}, Landroid/content/res/Resources;->getDimensionPixelOffset(I)I

    move-result v0

    sput v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->sItemLandWidth:I"""

new1 = """    iget-object v0, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyUi;->itemWLand()I

    move-result v0

    sput v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->sItemLandWidth:I"""

old2 = """    iget-object v0, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-virtual {v0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v0

    const v1, 0xc05015c

    invoke-virtual {v0, v1}, Landroid/content/res/Resources;->getDimensionPixelOffset(I)I

    move-result v0

    sput v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->sItemPortWidth:I"""

new2 = """    iget-object v0, p0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyUi;->itemWPortrait()I

    move-result v0

    sput v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;->sItemPortWidth:I"""

print('m1', s.count(old1), 'm2', s.count(old2))
if s.count(old1) == 1 and s.count(old2) == 1:
    s = s.replace(old1, new1).replace(old2, new2)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('manager patched')
