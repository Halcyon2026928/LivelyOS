# -*- coding: utf-8 -*-
"""提取新搬运方法体，并对其中所有 外部类 引用做存在性校验（方法/字段）。"""
import re, os, io, subprocess, sys
D = r"D:\灵动窗口_5200\work\c17_smali3"
SRC = os.path.join(D, r"com\android\server\wm\FloatHandleController.smali")
KEYS = [
 "$r8$lambda$-Rrp7xFvYTJTRqoCUaORGC-XQrw",
 "$r8$lambda$9gj4DmHKDeO62A-oAdTBuc7M6x8",
 "$r8$lambda$B-9X-rTehnM-xkfmrg13YbftoUY",
 "$r8$lambda$sm2vIHMb3LQLzgADN1kI95b-fI0",
 "lambda$hideLivelyPanel$35",
 "lambda$isSupporLivelyWithToast$29",
 "lambda$isSupporLivelyWithToast$30",
 "lambda$moveLivelyToFront$34",
 "lambda$onLivelyExit$37",
 "lambda$removeFloatHandleInner$9",
]
lines = io.open(SRC, encoding="utf-8").read().split("\n")
bodies = {}
i = 0
while i < len(lines):
    if lines[i].startswith(".method"):
        j = i + 1
        while j < len(lines) and not lines[j].startswith(".end method"):
            j += 1
        sig = lines[i]
        for k in KEYS:
            if k + "(" in sig:
                bodies.setdefault(k, []).extend(lines[i:j+1])
        i = j + 1
    else:
        i += 1

# 收集所有引用
refs = set()
for k, b in bodies.items():
    for ln in b:
        for m in re.finditer(r'\bL([\w/$]+);->([^\s(]+)(\([^)]*\)\S+)?', ln):
            refs.add((m.group(1), m.group(2), m.group(3) or ""))
print("methods found:", sorted(bodies.keys()))
print("distinct refs:", len(refs))

# 建立索引：类 -> 方法名集合 / 字段名集合（仅 c17_smali3 内）
idx = {}
for root, dirs, files in os.walk(D):
    for f in files:
        if not f.endswith(".smali"):
            continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, D).replace("\\", "/")
        cls = rel[:-6]
        ms, fs = set(), set()
        for ln in io.open(p, encoding="utf-8", errors="ignore"):
            if ln.startswith(".method"):
                mm = re.search(r'([^\s]+)\(', ln)
                if mm:
                    ms.add(mm.group(1))
            elif ln.startswith(".field"):
                mm = re.search(r'([^\s:]+)\s*:', ln)
                if mm:
                    fs.add(mm.group(1))
        idx[cls] = (ms, fs)

bad = []
for cls, name, desc in sorted(refs):
    if cls.startswith("android/") or cls.startswith("java/") or cls.startswith("com/android/internal/"):
        continue
    if cls not in idx:
        bad.append(("CLASS-MISSING", cls, name))
        continue
    ms, fs = idx[cls]
    if desc:
        if name not in ms and name not in ("<init>", "<clinit>"):
            bad.append(("METHOD-MISSING", cls, name + desc))
    else:
        if name not in fs:
            bad.append(("FIELD-MISSING", cls, name))
for b in bad:
    print("  !!", b)
print("bad total:", len(bad))
