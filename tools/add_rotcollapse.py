# -*- coding: utf-8 -*-
import os
P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
L=open(P,encoding='utf-8').read().split('\n')
s=None
for i,l in enumerate(L):
    if l.strip().startswith('.method public onConfigurationChange('): s=i; break
e=s
while L[e].strip()!='.end method': e+=1
body='\n'.join(L[s:e+1])
add=0

a1="""    :cond_6
    invoke-direct {p0}, Lcom/android/server/wm/FloatHandleController;->loadResource()V"""
assert body.count(a1)==1, "锚点1=%d"%body.count(a1)
b1=a1+"""

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_livelycfg

    new-instance v0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;

    invoke-direct {v0, p0, p1, p2, p3}, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;-><init>(Lcom/android/server/wm/FloatHandleController;Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V

    invoke-direct {p0, v0}, Lcom/android/server/wm/FloatHandleController;->postUiHandler(Ljava/lang/Runnable;)V

    :cond_livelycfg"""
body=body.replace(a1,b1,1); add+=b1.count('\n')-a1.count('\n')

a2="    if-eqz v0, :cond_4c"
assert body.count(a2)==1, "锚点2=%d"%body.count(a2)
b2=a2+"""

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_lively_reset

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    if-eqz v0, :cond_4c

    :cond_lively_reset"""
body=body.replace(a2,b2,1); add+=b2.count('\n')-a2.count('\n')

L[s:e+1]=body.split('\n')
src='\n'.join(L)

a3="# direct methods\n"
assert src.count(a3)==1, "锚点3=%d"%src.count(a3)
bridge=a3+"""
.method public static synthetic $r8$lambda$LivelyConfigChange(Lcom/android/server/wm/FloatHandleController;Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V
    .registers 4

    invoke-direct {p0, p1, p2, p3}, Lcom/android/server/wm/FloatHandleController;->lambda$onConfigurationChange$14(Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V

    return-void
.end method
"""
src=src.replace(a3,bridge,1); add+=bridge.count('\n')-a3.count('\n')
open(P,'w',encoding='utf-8',newline='\n').write(src)
print("FloatHandleController.smali  新增 %d 行 / 删除 0 行"%add)

W=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController$$ExternalSyntheticLambdaLivelyConfig.smali"
cls=""".class public final synthetic Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Landroid/content/res/Configuration;

.field public final synthetic f$2:Landroid/content/res/Configuration;

.field public final synthetic f$3:I


# direct methods
.method public synthetic constructor <init>(Lcom/android/server/wm/FloatHandleController;Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V
    .registers 5

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$1:Landroid/content/res/Configuration;

    iput-object p3, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$2:Landroid/content/res/Configuration;

    iput p4, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$3:I

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 5

    .line 0
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$1:Landroid/content/res/Configuration;

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$2:Landroid/content/res/Configuration;

    iget v3, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyConfig;->f$3:I

    invoke-static {v0, v1, v2, v3}, Lcom/android/server/wm/FloatHandleController;->$r8$lambda$LivelyConfigChange(Lcom/android/server/wm/FloatHandleController;Landroid/content/res/Configuration;Landroid/content/res/Configuration;I)V

    return-void
.end method
"""
open(W,'w',encoding='utf-8',newline='\n').write(cls)
print("新增文件 %s  新增 %d 行 / 删除 0 行"%(os.path.basename(W),cls.count('\n')))