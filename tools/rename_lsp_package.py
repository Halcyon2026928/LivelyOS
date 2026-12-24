# -*- coding: utf-8 -*-
"""LSP 模块包名重命名：io.github.halcyon2026928.livelyos -> io.github.halcyon2026928.gt8livelyos"""
import os, io, shutil

ROOT = r"D:\灵动窗口_5200\lsp-module"
OLD = "io.github.halcyon2026928.livelyos"
NEW = "io.github.halcyon2026928.gt8livelyos"

SKIP_DIRS = {"build", ".idea", "libs"}

# 1) 文本替换
changed = 0
count = 0
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in files:
        if not f.endswith((".java", ".xml", ".list", ".prop", "xposed_init")):
            continue
        p = os.path.join(root, f)
        try:
            s = io.open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, IsADirectoryError):
            continue
        if OLD not in s:
            continue
        n = s.count(OLD)
        io.open(p, "w", encoding="utf-8", newline="").write(s.replace(OLD, NEW))
        changed += 1
        count += n

print("text files changed:", changed, "occurrences:", count)

# 2) 目录改名（自底向上，先改最深的）
base = os.path.join(ROOT, "src", "main", "java")
old_dir = os.path.join(base, "io", "github", "halcyon2026928", "livelyos")
new_dir = os.path.join(base, "io", "github", "halcyon2026928", "gt8livelyos")
if os.path.isdir(old_dir):
    if os.path.isdir(new_dir):
        shutil.rmtree(new_dir)
    os.rename(old_dir, new_dir)
    print("dir renamed:", old_dir, "->", new_dir)
else:
    print("old dir missing:", old_dir)
