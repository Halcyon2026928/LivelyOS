import io, os

# 1. revert wrap in ensureLively
p = r'work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali'
s = io.open(p, encoding='utf-8').read()
old = """    invoke-static {v2}, Lcom/android/server/wm/floathandle/LivelyResCtx;->wrap(Landroid/content/Context;)Landroid/content/Context;

    move-result-object v2

"""
print('wrap hits:', s.count(old))
if s.count(old) == 1:
    s = s.replace(old, '')
    io.open(p, 'w', encoding='utf-8').write(s)
    print('wrap removed')

# 2. delete LivelyResCtx class
q = r'work\c17_smali3\com\android\server\wm\floathandle\LivelyResCtx.smali'
if os.path.exists(q):
    os.remove(q)
    print('LivelyResCtx.smali deleted')
