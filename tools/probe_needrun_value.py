# -*- coding: utf-8 -*-
"""在 getFloatHandleInfo 的 mNeedRun 判定前打一条探针：needRun 到底是 true 还是 false。"""
import io
p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali"
src = io.open(p, encoding='utf-8').read()
lines = src.splitlines()

anchor = None
for i, l in enumerate(lines):
    if 'iget-boolean v13, v0, Lcom/android/server/wm/ExitFlexibleTaskToFloatStrategy;->mNeedRun:Z' in l:
        anchor = i
        break
assert anchor is not None
print("anchor:", anchor + 1, lines[anchor].strip())

probe = [
    "",
    "    # flexwin 探针: mNeedRun 实测",
    "    new-instance v10, Ljava/lang/StringBuilder;",
    "",
    "    invoke-direct {v10}, Ljava/lang/StringBuilder;-><init>()V",
    "",
    "    const-string v11, \"gfhi needRun=\"",
    "",
    "    invoke-virtual {v10, v11}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v10",
    "",
    "    invoke-virtual {v10, v13}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v10",
    "",
    "    invoke-virtual {v10}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;",
    "",
    "    move-result-object v10",
    "",
    "    const-string v11, \"LivelyPort\"",
    "",
    "    invoke-static {v11, v10}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I",
]
# 探针要放在 iget-boolean 之后（v13 已加载）
new = lines[:anchor + 1] + probe + lines[anchor + 1:]
io.open(p, 'w', encoding='utf-8', newline='\n').write("\n".join(new) + "\n")
print("新增行数:", len(probe), " 删除 0")
print("总行:", len(lines), "->", len(new))
