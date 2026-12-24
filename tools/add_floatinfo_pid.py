# -*- coding: utf-8 -*-
"""给 FloatHandleInfo 补 donor 的 public pid:I 字段（C17 原厂无此字段
，LivelyViewMemoryCpuPolicy→updateFloatHandleInfoPid 会 NoSuchFieldError）。"""
import io
p = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleInfo.smali"
t = io.open(p, encoding='utf-8').read()
assert 'FloatHandleInfo;->pid:I' not in t
anchor = '.field public packageName:Ljava/lang/String;'
assert t.count(anchor) == 1
t = t.replace(anchor, anchor + '\n\n.field public pid:I')
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print("FloatHandleInfo.smali: 新增 1 行字段 .field public pid:I，删除 0 行")
