# -*- coding: utf-8 -*-
"""在 exeAddFloatView 的 addView() 之后，对 info.type==1（后台运行 needRun 标记）
展开 lively 面板（复用官方 onFloatHandleViewSingleTapUp -> ensureLively + showView）。
最小化（type!=1）保持原收球行为，两条链路由此分叉。"""
import io, os, re

p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleViewManager.smali"
src = io.open(p, encoding='utf-8').read()
lines = src.splitlines()

# 定位 exeAddFloatView 方法块
start = None
for i, l in enumerate(lines):
    if l.strip().startswith('.method private exeAddFloatView'):
        start = i
        break
assert start is not None, "exeAddFloatView not found"
end = start
while '.end method' not in lines[end]:
    end += 1

anchor = None
for k in range(start, end):
    if 'FloatHandleViewManager;->addView()V' in lines[k] and lines[k].lstrip().startswith('invoke-virtual'):
        anchor = k
        break
assert anchor is not None, "addView()V call not found in exeAddFloatView"
print("anchor line:", anchor + 1, lines[anchor].strip())

insert = [
    "",
    "    # flexwin: 后台运行(needRun, info.type==1) 收球后立即展开 lively 实时画面面板；最小化(type!=1) 保持原收球",
    "    const/4 v2, 0x1",
    "",
    "    iget v0, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I",
    "",
    "    if-ne v0, v2, :cond_flexwin_no_lively",
    "",
    "    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z",
    "",
    "    move-result v0",
    "",
    "    if-eqz v0, :cond_flexwin_no_lively",
    "",
    "    const-string v0, \"LivelyPort\"",
    "",
    "    const-string v1, \"miniRun -> show lively panel\"",
    "",
    "    invoke-static {v0, v1}, Landroid/util/Slog;->i(Ljava/lang/String;Ljava/lang/String;)I",
    "",
    "    invoke-virtual {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->onFloatHandleViewSingleTapUp()V",
    "",
    "    :cond_flexwin_no_lively",
]

new_lines = lines[:anchor + 1] + insert + lines[anchor + 1:]
out = "\n".join(new_lines) + ("\n" if src.endswith("\n") else "")
io.open(p, 'w', encoding='utf-8', newline='\n').write(out)

added = sum(1 for l in insert if l.strip() and not l.strip().startswith('#'))
print("新增行数(含空行):", len(insert), " 有效代码行:", added)
print("文件: exeAddFloatView  新增 %d  删除 0" % len(insert))
print("smali 总行 %d -> %d" % (len(lines), len(new_lines)))
