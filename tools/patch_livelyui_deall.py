import io

D = r'work\audit_lively4\com\android\server\wm\floathandle'

# ---------- 1. Adapter.onCreateViewHolder: inflate -> LivelyUi.item ----------
p = D + r'\LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter.smali'
s = io.open(p, encoding='utf-8').read()
old = """    invoke-virtual {p1}, Landroid/view/ViewGroup;->getContext()Landroid/content/Context;

    move-result-object v0

    invoke-static {v0}, Landroid/view/LayoutInflater;->from(Landroid/content/Context;)Landroid/view/LayoutInflater;

    move-result-object v0

    const v1, 0xc090454

    const/4 v2, 0x0

    invoke-virtual {v0, v1, p1, v2}, Landroid/view/LayoutInflater;->inflate(ILandroid/view/ViewGroup;Z)Landroid/view/View;

    move-result-object v0"""
new = """    invoke-virtual {p1}, Landroid/view/ViewGroup;->getContext()Landroid/content/Context;

    move-result-object v0

    invoke-static {v0}, Lcom/android/server/wm/floathandle/LivelyUi;->item(Landroid/content/Context;)Landroid/view/View;

    move-result-object v0"""
print('adapter match:', s.count(old))
if s.count(old) == 1:
    io.open(p, 'w', encoding='utf-8').write(s.replace(old, new))
    print('adapter patched')

# ---------- 2. NotificationHelper: getString -> LivelyUi.runText/endRunText ----------
p = D + r'\LivelyNotificationHelper.smali'
s = io.open(p, encoding='utf-8').read()
old1 = """    iget-object v7, p0, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;->mContext:Landroid/content/Context;

    const v8, 0xc04026a

    filled-new-array {p1}, [Ljava/lang/Object;

    move-result-object v9

    invoke-virtual {v7, v8, v9}, Landroid/content/Context;->getString(I[Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v7"""
new1 = """    invoke-static {p1}, Lcom/android/server/wm/floathandle/LivelyUi;->runText(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v7"""
old2 = """    iget-object v0, p0, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;->mContext:Landroid/content/Context;

    const v3, 0xc040278

    filled-new-array {p1}, [Ljava/lang/Object;

    move-result-object v4

    invoke-virtual {v0, v3, v4}, Landroid/content/Context;->getString(I[Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v0"""
new2 = """    invoke-static {p1}, Lcom/android/server/wm/floathandle/LivelyUi;->endRunText(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0"""
print('notif matches:', s.count(old1), s.count(old2))
if s.count(old1) == 1 and s.count(old2) == 1:
    s = s.replace(old1, new1).replace(old2, new2)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('notif patched')

# ---------- 3. LivelyUi: add runText / endRunText ----------
p = D + r'\LivelyUi.smali'
s = io.open(p, encoding='utf-8').read()
add = """
.method public static endRunText(Ljava/lang/String;)Ljava/lang/String;
    .registers 3

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "\\u201c"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, "\\u201d\\u5df2\\u7ed3\\u675f\\u540e\\u53f0\\u8fd0\\u884c"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method


.method public static runText(Ljava/lang/String;)Ljava/lang/String;
    .registers 3

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "\\u201c"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, "\\u201d\\u6b63\\u5728\\u540e\\u53f0\\u8fd0\\u884c"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

"""
anchor = ".method private constructor <init>()V"
print('ui anchor:', s.count(anchor))
if s.count(anchor) == 1:
    s = s.replace(anchor, add.lstrip('\n') + anchor, 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('LivelyUi methods added')
