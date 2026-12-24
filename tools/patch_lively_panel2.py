# -*- coding: utf-8 -*-
# 阶段A：FloatHandleInfo 补 lively 字段/方法；FloatHandleViewManager 补 onLiveLyViewRemoved 等
import io

FHI = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleInfo.smali'
WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, t):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)


def sub1(t, old, new, tag):
    assert t.count(old) == 1, '[%s] anchor=%d' % (tag, t.count(old))
    return t.replace(old, new)


# ---- FloatHandleInfo ----
t = rd(FHI)
# 先去重重复的 type 字段
while t.count('.field public type:I\n\n.field public type:I\n') >= 1:
    t = t.replace('.field public type:I\n\n.field public type:I\n', '.field public type:I\n', 1)
add = 0
if 'public appName:Ljava/lang/String;' not in t:
    t = sub1(t, '.field public componentName:Landroid/content/ComponentName;\n',
             '.field public appName:Ljava/lang/String;\n\n.field public componentName:Landroid/content/ComponentName;\n', 'f-appName')
    add += 3
if 'public snapShot:Landroid/graphics/Bitmap;' not in t:
    t = sub1(t, '.field public side:I\n',
             '.field public snapShot:Landroid/graphics/Bitmap;\n\n.field public side:I\n', 'f-snapShot')
    add += 3
if 'public uid:I' not in t:
    t = sub1(t, '.field public userId:I\n', '.field public uid:I\n\n.field public userId:I\n', 'f-uid')
    add += 3
if 'showSpace:Z' not in t:
    t = sub1(t, '.field public type:I\n', '.field public volatile showSpace:Z\n\n.field public type:I\n', 'f-showSpace')
    add += 3
if 'notShowExitToast:Z' not in t:
    t = sub1(t, '.field private isFloatVisible:Z\n',
             '.field private isFloatVisible:Z\n\n.field public volatile notShowExitToast:Z\n', 'f-notShowExitToast')
    add += 2
if 'isMute:Z' not in t:
    t = sub1(t, '.field public type:I\n', '.field public initMute:Z\n\n.field public isMute:Z\n\n.field public type:I\n', 'f-mute')
    add += 4
if 'icon:Landroid/graphics/Bitmap;' not in t:
    t = sub1(t, '.field private isFloatVisible:Z\n',
             '.field public icon:Landroid/graphics/Bitmap;\n\n.field private isFloatVisible:Z\n', 'f-icon')
    add += 3
# 去重重复的 type 字段
while t.count('.field public type:I\n') > 1:
    t = t.replace('.field public type:I\n\n.field public type:I\n', '.field public type:I\n', 1)

methods = '''
.method public isStaticToLively()Z
    .registers 2

    iget v0, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I

    const/4 v1, 0x2

    if-ne v0, v1, :cond_false

    const/4 v0, 0x1

    return v0

    :cond_false
    const/4 v0, 0x0

    return v0
.end method

.method public setFloatRect(Landroid/graphics/Rect;)V
    .registers 2

    iput-object p1, p0, Lcom/android/server/wm/floathandle/FloatHandleInfo;->mFloatRect:Landroid/graphics/Rect;

    return-void
.end method
'''
if 'isStaticToLively()Z' not in t:
    t = t.rstrip('\n') + '\n' + methods.strip('\n') + '\n'
    add += 6
wr(FHI, t)

# ---- FloatHandleViewManager ----
t = rd(WM)
addm = 0
if 'onLiveLyViewRemoved(Z)V' not in t:
    extra = '''
.method public updateForDoubleIconReduceToHalf()V
    .registers 1

    return-void
.end method

.method public onLiveLyViewRemoved(Z)V
    .registers 1

    return-void
.end method
'''
    t = t.rstrip('\n') + '\n' + extra.strip('\n') + '\n'
    addm += 4
wr(WM, t)

print('FloatHandleInfo +%d lines, FloatHandleViewManager +%d lines' % (add, addm))
