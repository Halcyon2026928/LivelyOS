# -*- coding: utf-8 -*-
"""全量校验：所有 D* lambda 副本 / host 内部对 host 的 $r8$lambda$ / lambda$xxx$N 引用，
   若 host 缺失但 donor 有，则整段搬运（逐指令，不改名）。"""
import re, os, sys, glob
D = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
HOST = os.path.join(D, "FloatHandleController.smali")
DONOR = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FloatHandleController.smali"
HOSTCLS = "Lcom/android/server/wm/FloatHandleController;"

def methods(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    out = {}
    i = 0
    while i < len(lines):
        m = re.match(r'\.method\s+(.*)$', lines[i])
        if m:
            sig = m.group(1)
            j = i + 1
            while j < len(lines) and not lines[j].startswith(".end method"):
                j += 1
            # key = name + descriptor
            mm = re.search(r'([^\s]+)\(([^)]*)\)(\S+)$', sig)
            key = mm.group(1) + "(" + mm.group(2) + ")" + mm.group(3) if mm else sig
            out[key] = lines[i:j+1]
            i = j + 1
        else:
            i += 1
    return out

host_lines = open(HOST, encoding="utf-8").read().split("\n")
host_m = methods(HOST)
donor_m = methods(DONOR)

# 收集引用：host 自身 + 所有 D*/Lively* 类
refs = {}
files = [HOST] + glob.glob(os.path.join(D, "FloatHandleController$$ExternalSyntheticLambda*.smali")) \
        + glob.glob(os.path.join(D, "FlexibleCaptionView$$ExternalSyntheticLambda*.smali"))
for f in files:
    txt = open(f, encoding="utf-8").read()
    for m in re.finditer(r'invoke-static(?:/range)?\s+\{[^}]*\},\s+' + re.escape(HOSTCLS) + r'->((?:\$r8\$lambda\$|lambda\$)[^\s(]+)\(([^)]*)\)(\S+)', txt):
        key = m.group(1) + "(" + m.group(2) + ")" + m.group(3)
        refs.setdefault(key, set()).add(os.path.basename(f))

print("refs to host:", len(refs))
missing = [k for k in refs if k not in host_m]
print("missing in host:", len(missing))
added = 0
for k in sorted(missing):
    if k not in donor_m:
        print("  !! donor 也没有:", k, sorted(refs[k]))
        continue
    host_lines.append("")
    body = donor_m[k]
    host_lines.extend(body)
    added += len(body) + 1
    print("  +", k, "from", sorted(refs[k])[:2], f"({len(body)} 行)")

if added:
    open(HOST, "w", encoding="utf-8", newline="\n").write("\n".join(host_lines))
print("appended lines:", added)
