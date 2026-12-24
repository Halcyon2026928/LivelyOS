import io
p = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView$MySurfaceView.smali"
lines = io.open(p, encoding="utf-8").read().splitlines(True)
start = None
end = None
for i, l in enumerate(lines):
    if "一次性探针：输出容器" in l:
        start = i - 1 if lines[i-1].strip() == ":try_start" else i
    if l.strip() == ":clip_calc":
        end = i
        break
assert start is not None and end is not None and end > start, (start, end)
removed = end - start
del lines[start:end]
out = "".join(lines).replace(".field mClipLogged:Z\n\n", "")
io.open(p, "w", encoding="utf-8", newline="\n").write(out)
print("removed", removed, "lines")
