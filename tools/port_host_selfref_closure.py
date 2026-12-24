# -*- coding: utf-8 -*-
"""校验 host 内部（含新搬运的桥接方法）对自身的所有 invoke-direct / invoke-static 目标是否存在。"""
import re, os
D = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
HOST = os.path.join(D, "FloatHandleController.smali")
DONOR = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FloatHandleController.smali"
HOSTCLS = "Lcom/android/server/wm/FloatHandleController;"

def parse(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    out = {}
    i = 0
    while i < len(lines):
        if lines[i].startswith(".method"):
            sig = lines[i][7:].strip()
            j = i + 1
            while j < len(lines) and not lines[j].startswith(".end method"):
                j += 1
            mm = re.search(r'([^\s]+)\(([^)]*)\)(\S+)$', sig)
            key = mm.group(1) + "(" + mm.group(2) + ")" + mm.group(3) if mm else sig
            out[key] = lines[i:j+1]
            i = j + 1
        else:
            i += 1
    return out

host_m = parse(HOST)
donor_m = parse(DONOR)
host_lines = open(HOST, encoding="utf-8").read().split("\n")

refs = {}
for ln in host_lines:
    m = re.search(r'invoke-(?:direct|static)(?:/range)?\s+\{[^}]*\},\s+' + re.escape(HOSTCLS) + r'->([^\s(]+)\(([^)]*)\)(\S+)', ln)
    if m:
        key = m.group(1) + "(" + m.group(2) + ")" + m.group(3)
        refs[key] = refs.get(key, 0) + 1

missing = [k for k in refs if k not in host_m]
print("self refs:", len(refs), "missing:", len(missing))
added = 0
for k in sorted(missing):
    if k in donor_m:
        host_lines.append("")
        host_lines.extend(donor_m[k])
        added += len(donor_m[k]) + 1
        print("  +", k, f"({len(donor_m[k])} 行)")
    else:
        print("  !! donor 无:", k)
if added:
    open(HOST, "w", encoding="utf-8", newline="\n").write("\n".join(host_lines))
print("appended:", added)
