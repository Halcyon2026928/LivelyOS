# -*- coding: utf-8 -*-
import os,re
P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(name):
    for dp,dn,fn in os.walk(P):
        if name in fn: return os.path.join(dp,name)
checks=[("FlexibleTaskController.smali","static synthetic lambda$onSwipeUPStart$103"),
        ("OplusZoomSettingsObserver.smali","isLivelySupportAndEnable()Z"),
        ("FloatHandleController.smali","getInstance()Lcom/android/server/wm/FloatHandleController;"),
        ("FloatHandleController.smali","hideLivelyPanel()V")]
for f,sig in checks:
    p=find(f)
    ok=sig in open(p,encoding='utf-8',errors='replace').read()
    print(("OK  " if ok else "缺失 ")+f+" -> "+sig)
p=find("MemBufferBatchRecorder$$ExternalSyntheticLambda0.smali")
t=open(p,encoding='utf-8',errors='replace').read() if p else ''
print("MemBufferBatchRecorder$$ExternalSyntheticLambda0:", "存在" if p else "缺失", "| Supplier接口:", ".implements Ljava/util/function/Supplier;" in t, "| 无参init:", "<init>()V" in t)