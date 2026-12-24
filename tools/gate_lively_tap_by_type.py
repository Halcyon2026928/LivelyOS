# -*- coding: utf-8 -*-
"""让「最小化」(FloatHandleInfo.type=0) 的球点击回到 C17 官方默认路径
（startActivityByFloatInfo 全屏恢复应用），只有「后台运行」(type=1) 的球才进 lively 面板。
依据：C17 原厂无 lively UI，官方最小化球点击即恢复应用；lively 分支是移植注入的，
按 C17 官方语义只应对 lively 态(type=1)生效。"""
import io, os

p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali"
t = io.open(p, encoding='utf-8').read()
lines = t.splitlines()

s = None
for i, l in enumerate(lines):
    if l.startswith('.method public onSingleTapUp('):
        s = i; break
e = s
while '.end method' not in lines[e]:
    e += 1

anchor = '    :cond_lively_tap'
idx = None
for k in range(s, e):
    if lines[k].strip() == anchor.strip():
        idx = k; break
assert idx is not None

ins = [
    "    # C17 官方语义：最小化(type=0) 的球点击走默认全屏恢复，不进 lively",
    "    if-gtz v3, :cond_lively_tap_end",
    "",
    "    const/4 v4, 0x0",
    "",
    "    invoke-interface {v0, v4}, Ljava/util/List;->get(I)Ljava/lang/Object;",
    "",
    "    move-result-object v4",
    "",
    "    check-cast v4, Lcom/android/server/wm/floathandle/FloatHandleInfo;",
    "",
    "    iget v4, v4, Lcom/android/server/wm/floathandle/FloatHandleInfo;->type:I",
    "",
    "    const/4 v5, 0x1",
    "",
    "    if-ne v4, v5, :cond_lively_tap_end",
    "",
]
lines[idx + 1:idx + 1] = ins
io.open(p, 'w', encoding='utf-8', newline='\n').write("\n".join(lines) + "\n")
print("FloatHandleView.smali onSingleTapUp: 新增 17 行 type 门控，删除 0 行")
