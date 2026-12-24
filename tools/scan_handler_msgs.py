# -*- coding: utf-8 -*-
"""列出 FloatHandleView 里所有向 mHandler 发消息的位置及上下文（what 常量）。"""
import io, re
P = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\floathandle\FloatHandleView.smali"
lines = io.open(P, encoding="utf-8").read().split("\n")
for i, ln in enumerate(lines):
    if re.search(r'Handler;->(sendEmptyMessage|sendMessage|sendMessageDelayed|sendEmptyMessageDelayed|obtainMessage)', ln):
        print("=" * 30, i + 1, ln.strip())
        for k in range(max(0, i - 10), min(len(lines), i + 3)):
            print(f"{k+1:6d}: {lines[k]}")
