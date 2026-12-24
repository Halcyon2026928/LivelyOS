# -*- coding: utf-8 -*-
"""C17 的 ITaskExt 无 setSkipFocus(Z)V（services.jar classes4.dex），
donor 的 4 处 setSkipFocus 调用在 5200 上必 NoSuchMethodError。
按 C17 官方 API 面（只有 setLively）移除这 4 条调用，其余逻辑不动。"""
import io

p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"
lines = io.open(p, encoding='utf-8').read().splitlines()
KEYS = "Lcom/android/server/wm/ITaskExt;->setSkipFocus(Z)V"
keep, removed = [], 0
for l in lines:
    if KEYS in l:
        removed += 1
        continue
    keep.append(l)
assert removed == 4, removed
io.open(p, 'w', encoding='utf-8', newline='\n').write("\n".join(keep) + "\n")
print("FloatHandleController.smali: 删除 4 行 setSkipFocus 调用，新增 0 行")
