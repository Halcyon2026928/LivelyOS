import io

p = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
s = io.open(p, encoding='utf-8').read()

old = """    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-direct {v1, v2, v0, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V"""

new = """    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mContext:Landroid/content/Context;

    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyResCtx;->wrap(Landroid/content/Context;)Landroid/content/Context;

    move-result-object v2

    invoke-direct {v1, v2, v0, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V"""

n = s.count(old)
print('matches:', n)
if n == 1:
    s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('patched')
