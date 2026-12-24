# -*- coding: utf-8 -*-
import sys

F = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"
raw = open(F, "rb").read()
crlf = raw.count(b"\r\n"); lf = raw.count(b"\n") - crlf
nl = "\r\n" if crlf > lf else "\n"
txt = raw.decode("utf-8")
if nl == "\r\n":
    txt = txt.replace("\r\n", "\n")

line = '    invoke-interface {v0, v1}, Lcom/android/server/wm/ITaskExt;->setSkipFocus(Z)V\n\n'
c = txt.count(line)
print("待删行出现次数: %d" % c)
if c != 2:
    sys.exit(1)
txt = txt.replace(line, "")

open(F, "wb").write(txt.replace("\n", nl).encode("utf-8"))
print("每处 -2/0，共删除 4 行")