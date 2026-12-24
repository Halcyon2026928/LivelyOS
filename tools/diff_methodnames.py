# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
def find(root,name):
    for dp,dn,fn in os.walk(root):
        if name in fn: return os.path.join(dp,name)
def names(path):
    s=set()
    for l in open(path,encoding='utf-8',errors='replace'):
        t=l.strip()
        if t.startswith('.method'): s.add(t[7:])
    return s
for f in ["FlexibleTaskController.smali","FloatHandleController.smali","FloatHandleViewManager.smali","FlexibleWindowManagerService.smali"]:
    a=find(D,f); b=find(P,f)
    if not a or not b: print(f,"找不到",a,b); continue
    na,nb=names(a),names(b)
    only_a=sorted(x for x in na-nb)
    print("="*60); print(f,"官方独有 %d 个方法:"%len(only_a))
    for x in only_a: print("  "+x[:150])