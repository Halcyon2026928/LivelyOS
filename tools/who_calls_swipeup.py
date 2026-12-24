# -*- coding: utf-8 -*-
import os
def enclosing(path,lineno):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    for i in range(lineno-1,-1,-1):
        t=L[i].strip()
        if t.startswith('.method'): return i+1,t
    return None,None
jobs=[(r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali",79293),
      (r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali",106725)]
for p,ln in jobs:
    r=enclosing(p,ln)
    print("%s\n  第%d行 所在方法: %s"%(os.path.basename(os.path.dirname(p)),ln,(r[1] or '未找到')[:140]))