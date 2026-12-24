import io

p = r'work\audit_lively4\com\android\server\wm\floathandle\LivelyUi.smali'
s = io.open(p, encoding='utf-8').read()

old = """.method private static dp(F)I
    .registers 2

    .line 48
    sget v0, Lcom/android/server/wm/floathandle/LivelyUi;->sDensity:F

    mul-float/2addr p0, v0

    const/high16 v0, 0x3f000000    # 0.5f

    add-float/2addr p0, v0

    float-to-int p0, p0

    return p0
.end method"""

new = """.method private static dp(F)I
    .registers 3

    # 5200 override density = 480(3.0)，3820 写死的 3.5 会让面板整体偏大 17%
    invoke-static {}, Landroid/content/res/Resources;->getSystem()Landroid/content/res/Resources;
    move-result-object v0

    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0

    iget v0, v0, Landroid/util/DisplayMetrics;->density:F

    mul-float v1, p0, v0

    const/high16 v0, 0x3f000000    # 0.5f

    add-float/2addr v1, v0

    float-to-int v0, v1

    return v0
.end method"""

print('dp matches:', s.count(old))
if s.count(old) == 1:
    io.open(p, 'w', encoding='utf-8').write(s.replace(old, new))
    print('dp patched')
