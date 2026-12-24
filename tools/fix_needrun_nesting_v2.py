# -*- coding: utf-8 -*-
"""修正 getFloatHandleInfo 的嵌套：userPos 分支跳转不应跳过 needRun→type=1 段。
照 donor 官方结构：userPos 的 if 结束后独立执行 needRun 段。"""
import io
p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\ExitFlexibleTaskToFloatStrategy.smali"
lines = io.open(p, encoding='utf-8').read().splitlines()

start = None
for i, l in enumerate(lines):
    if l.startswith('.method private getFloatHandleInfo'):
        start = i
        break
end = start
while '.end method' not in lines[end]:
    end += 1
print("method", start + 1, "-", end + 1)

# 1) 方法内 :cond_18a 的两处 userPos 跳出改为 :cond_needrun
changed = 0
for k in range(start, end):
    l = lines[k]
    if l.strip() == 'if-eqz v4, :cond_18a' or l.strip() == 'if-eqz v6, :cond_18a':
        lines[k] = l.replace(':cond_18a', ':cond_needrun')
        print("  retarget:", k + 1, lines[k].strip())
        changed += 1

# 2) 在 iget-boolean mNeedRun 之前插入 :cond_needrun 标签
anchor = None
for k in range(start, end):
    if '->mNeedRun:Z' in lines[k] and lines[k].strip().startswith('iget-boolean'):
        anchor = k
        break
assert anchor is not None
lines.insert(anchor, "    :cond_needrun")

io.open(p, 'w', encoding='utf-8', newline='\n').write("\n".join(lines) + "\n")
print("跳转改写:", changed, " 新增标签行: 1  删除 0")
