# -*- utf-8 -*-
import subprocess, re, collections

AAPT = r"D:\sdk\build-tools\36.0.0\aapt2.exe"
DONOR = r"D:\gt8p\tmp_5200_se_files\oplus-framework-res.apk"
C17 = r"D:\灵动窗口_5200\work\c17_oplus-framework-res.apk"
res_rx = re.compile(r"^\s+resource (0x[0-9a-f]+) ([A-Za-z0-9_.]+)/(\S+?)(?:\s+(PUBLIC|PRIVATE))?\s*$")
val_rx = re.compile(r"^\s+\((.*?)\)\s*(.*)$")


def parse(p):
    txt = subprocess.run([AAPT, "dump", "resources", p], capture_output=True).stdout.decode("utf-8", "replace")
    items, cur = {}, None
    for line in txt.splitlines():
        m = res_rx.match(line)
        if m:
            cur = (m.group(2), m.group(3))
            items[cur] = {"id": m.group(1), "vals": []}
            continue
        m = val_rx.match(line)
        if m and cur and m.group(2):
            items[cur]["vals"].append(m.group(2).strip())
    for v in items.values():
        v["sig"] = " | ".join(sorted(set(v["vals"])))
    return items


d, c = parse(DONOR), parse(C17)
both = set(d) & set(c)

fw_ref = re.compile(r"^@0x01[0-9a-f]{6}$")
real_diff = []
ref_only = 0
for k in sorted(both):
    if k[0] == "id":
        continue
    a, b = d[k]["sig"], c[k]["sig"]
    if a == b:
        continue
    if fw_ref.match(a) and fw_ref.match(b):
        ref_only += 1
        continue
    real_diff.append((k, a, b))

print("same-name entries:", len(both))
print("plain framework-id ref drift (equivalent):", ref_only)
print("REAL value diff:", len(real_diff))
print()
by_type = collections.Counter(k[0] for k, _, _ in real_diff)
for t, n in by_type.most_common():
    print("  %-12s %d" % (t, n))
print()
for k, a, b in real_diff[:40]:
    print("  %-10s %-40s\n      donor: %s\n      c17  : %s" % (k[0], k[1], a[:130], b[:130]))

# lively 相关条目在两边的情况
print("\n=== lively-related entries ===")
lv = [k for k in set(d) | set(c) if "lively" in k[1].lower() or "flexible_mute" in k[1].lower()]
print("count:", len(lv))
for k in sorted(lv):
    tag = "both" if k in both else ("donor" if k in d else "c17")
    print("  %-8s %-12s %s" % (tag, k[0], k[1]))
