import io

p = r'work\c17_smali3\com\android\server\wm\FloatHandleController.smali'
s = io.open(p, encoding='utf-8').read()

if 'getAdjustAppBitmap' in s and "FloatHandleInfo;->icon:Landroid/graphics/Bitmap;" in s:
    print('already patched')
    raise SystemExit

anchor = """    monitor-exit v3
    :try_end_91
    .catchall {:try_start_72 .. :try_end_91} :catchall_cc

    .line 1806
    const-string v1, "FloatHandleController"
"""
assert s.count(anchor) == 1, s.count(anchor)

patch = """    monitor-exit v3
    :try_end_91
    .catchall {:try_start_72 .. :try_end_91} :catchall_cc

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v1

    if-eqz v1, :cond_lively_name

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    iget-object v2, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->packageName:Ljava/lang/String;

    iget v3, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->userId:I

    invoke-static {v1, v2, v3}, Lcom/android/server/wm/FlexibleWindowUtils;->getAppName(Landroid/content/Context;Ljava/lang/String;I)Ljava/lang/String;

    move-result-object v1

    iput-object v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->appName:Ljava/lang/String;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    iget-object v2, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->packageName:Ljava/lang/String;

    iget v3, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->userId:I

    invoke-static {v1, v2, v3}, Lcom/android/server/wm/FlexibleWindowUtils;->getAdjustAppBitmap(Landroid/content/Context;Ljava/lang/String;I)Landroid/graphics/Bitmap;

    move-result-object v1

    iput-object v1, v0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->icon:Landroid/graphics/Bitmap;

    :cond_lively_name
    .line 1806
    const-string v1, "FloatHandleController"
"""

s = s.replace(anchor, patch)
io.open(p, 'w', encoding='utf-8').write(s)
print('patched ok')
