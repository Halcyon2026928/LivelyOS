# -*- coding: utf-8 -*-
"""跨类成员校验：只查本轮改动/新增文件的引用，目标类库 = c17_smali3 + smali4_cur。"""
import io, os, re, glob
BASE = r"D:\灵动窗口_5200\work"
SRC3 = os.path.join(BASE, "c17_smali3")
SRC4 = os.path.join(BASE, "smali4_cur")
WM = r"com\android\server\wm"

targets = []
for pat in ["FloatHandleController*.smali", "FlexibleCaptionView*.smali",
            "FloatHandleView.smali", "LivelyFloatHandleViewManager.smali"]:
    targets += glob.glob(os.path.join(SRC3, WM, pat))

idx = {}
for root_dir in (SRC3, SRC4):
    for root, dirs, files in os.walk(root_dir):
        for f in files:
            if not f.endswith(".smali"):
                continue
            rel = os.path.relpath(os.path.join(root, f), root_dir).replace("\\", "/")[:-6]
            ms, fs = set(), set()
            for ln in io.open(os.path.join(root, f), encoding="utf-8", errors="ignore"):
                s = ln.strip()
                if s.startswith(".method"):
                    mm = re.search(r'([^\s(]+)\(', s)
                    if mm:
                        ms.add(mm.group(1))
                elif s.startswith(".field"):
                    mm = re.search(r'([^\s:]+):', s)
                    if mm:
                        fs.add(mm.group(1))
            if rel in idx:
                a, b = idx[rel]
                idx[rel] = (a | ms, b | fs)
            else:
                idx[rel] = (ms, fs)

bad = {}
for t in targets:
    base = os.path.basename(t)
    txt = io.open(t, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'L([\w/$]+);->(\S+)', txt):
        cls, rest = m.group(1), m.group(2)
        mm = re.match(r'^([^\s(]+)(\([^)]*\)\S+)?', rest)
        name = mm.group(1)
        desc = mm.group(2) or ""
        if cls.startswith(("android/", "java/", "com/android/internal/", "dalvik/", "libcore/")):
            continue
        if cls.startswith("com/android/server/wm/"):
            short = cls
        else:
            continue
        if cls == "com/android/server/wm/FloatHandleController" and name.startswith("lambda$"):
            continue
        if short not in idx:
            bad.setdefault(("CLASS", short), set()).add(base)
            continue
        ms, fs = idx[short]
        if desc:
            if name in ("<init>", "<clinit>"):
                continue
            if name not in ms:
                bad.setdefault(("METHOD", short, name + desc), set()).add(base)
        else:
            if name not in fs:
                bad.setdefault(("FIELD", short, name), set()).add(base)

print("targets:", len(targets), "bad:", len(bad))
for k in sorted(bad):
    print("  !!", k, sorted(bad[k]))
