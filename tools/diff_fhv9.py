# -*- coding: utf-8 -*-
import io, difflib
A = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView" + chr(36) + "9.smali"
B = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\floathandle\FloatHandleView" + chr(36) + "9.smali"
a = io.open(A, encoding="utf-8").read().split("\n")
b = io.open(B, encoding="utf-8").read().split("\n")
print("c17", len(a), "donor", len(b))
for l in difflib.unified_diff(a, b, "c17", "donor", n=4, lineterm=""):
    print(l)
