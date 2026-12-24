# -*- coding: utf-8 -*-
import os
W=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController$$ExternalSyntheticLambdaLivelySwipeFilter.smali"
cls='''.class public final synthetic Lcom/android/server/wm/FlexibleTaskController$$ExternalSyntheticLambdaLivelySwipeFilter;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/util/function/Predicate;


# direct methods
.method public synthetic constructor <init>()V
    .registers 1

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public final test(Ljava/lang/Object;)Z
    .registers 2

    .line 0
    check-cast p1, Lcom/android/server/wm/Task;

    invoke-static {p1}, Lcom/android/server/wm/FlexibleTaskController;->lambda$onSwipeUPStart$103(Lcom/android/server/wm/Task;)Z

    move-result p1

    return p1
.end method
'''
open(W,'w',encoding='utf-8',newline='\n').write(cls)
print("新增文件 %s  新增 %d 行 / 删除 0 行"%(os.path.basename(W),cls.count('\n')))

P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
L=open(P,encoding='utf-8').read().split('\n')
si=None
for i,l in enumerate(L):
    if l.strip()=='.method public onSwipeUPStart()V': si=i; break
assert si is not None
ei=si
while L[ei].strip()!='.end method': ei+=1
# 在 .local v2 之后插入
anchor=None
for k in range(si,ei):
    if L[k].strip().startswith('.local v2, "tasks"'):
        anchor=k; break
assert anchor is not None, "未找到 tasks 局部变量声明"
block='''
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v3

    invoke-virtual {v3}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupportAndEnable()Z

    move-result v3

    if-eqz v3, :cond_lively_swipe

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v3

    invoke-virtual {v3}, Lcom/android/server/wm/FloatHandleController;->hideLivelyPanel()V

    invoke-virtual {v2}, Ljava/util/ArrayList;->stream()Ljava/util/stream/Stream;

    move-result-object v3

    new-instance v4, Lcom/android/server/wm/FlexibleTaskController$$ExternalSyntheticLambdaLivelySwipeFilter;

    invoke-direct {v4}, Lcom/android/server/wm/FlexibleTaskController$$ExternalSyntheticLambdaLivelySwipeFilter;-><init>()V

    invoke-interface {v3, v4}, Ljava/util/stream/Stream;->filter(Ljava/util/function/Predicate;)Ljava/util/stream/Stream;

    move-result-object v3

    new-instance v4, Lcom/android/server/onetrace/MemBufferBatchRecorder$$ExternalSyntheticLambda0;

    invoke-direct {v4}, Lcom/android/server/onetrace/MemBufferBatchRecorder$$ExternalSyntheticLambda0;-><init>()V

    invoke-static {v4}, Ljava/util/stream/Collectors;->toCollection(Ljava/util/function/Supplier;)Ljava/util/stream/Collector;

    move-result-object v4

    invoke-interface {v3, v4}, Ljava/util/stream/Stream;->collect(Ljava/util/stream/Collector;)Ljava/lang/Object;

    move-result-object v3

    move-object v2, v3

    check-cast v2, Ljava/util/ArrayList;

    :cond_lively_swipe'''.split('\n')
new=L[:anchor+1]+block+L[anchor+1:]
open(P,'w',encoding='utf-8',newline='\n').write('\n'.join(new))
print("FlexibleTaskController.smali  新增 %d 行 / 删除 0 行"%(len(block)))