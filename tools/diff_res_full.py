# -*- utf-8 -*-
import subprocess, re, collections, io

AAPT = r"D:\sdk\build-tools\36.0.0\aapt2.exe"
DONOR = r"D:\gt8p\tmp_5200_se_files\oplus-framework-res.apk"
C17 = r"D:\灵动窗口_5200\work\c17_oplus-framework-res.apk"

res_rx = re.compile(r"^\s+resource (0x[0-9a-f]+) ([A-Za-z0-9_.]+)/(\S+?)(?:\s+(PUBLIC|PRIVATE))?\s*$")
val_rx = re.compile(r"^\s+\((.*?)\)\s*(.*)$")


def dump(path):
    out = subprocess.run([AAPT, "dump", "resources", path], capture_output=True)
    return out.stdout.decode("utf-8", "replace")


def parse(txt):
    items = {}
    cur = None
    for line in txt.splitlines():
        m = res_rx.match(line)
        if m:
            cur = (m.group(2), m.group(3))
            items[cur] = {"id": m.group(1), "vals": []}
            continue
        m = val_rx.match(line)
        if m and cur is not None and m.group(2):
            items[cur]["vals"].append(m.group(2).strip())
    for v in items.values():
        v["sig"] = " | ".join(sorted(set(v["vals"])))
    return items


d = parse(dump(DONOR))
c = parse(dump(C17))
print("donor entries", len(d), " c17 entries", len(c))

dt = collections.Counter(k[0] for k in d)
ct = collections.Counter(k[0] for k in c)
print("\n%-16s %7s %7s %8s" % ("type", "donor", "c17", "delta"))
for t in sorted(set(dt) | set(ct), key=lambda x: -(dt[x] + ct[x])):
    print("%-16s %7d %7d %8d" % (t, dt[t], ct[t], ct[t] - dt[t]))

only_d = sorted(set(d) - set(c))
only_c = sorted(set(c) - set(d))
diff_val = [k for k in sorted(set(d) & set(c)) if k[0] != "id" and d[k]["sig"] != c[k]["sig"]]
id_shift = [k for k in sorted(set(d) & set(c)) if d[k]["id"] != c[k]["id"]]

print("\nonly-in-donor %d, only-in-c17 %d, value-diff %d, id-shift %d"
      % (len(only_d), len(only_c), len(diff_val), len(id_shift)))

print("\n--- only in donor (by type) ---")
for t, n in collections.Counter(k[0] for k in only_d).most_common():
    print("  %-12s %4d" % (t, n))
print("--- only in c17 (by type) ---")
for t, n in collections.Counter(k[0] for k in only_c).most_common():
    print("  %-12s %4d" % (t, n))

print("\n--- only in donor, first 30 ---")
for k in only_d[:30]:
    print("  %-10s %-42s %s" % (k[0], k[1], d[k]["id"]))
print("--- only in c17, first 20 ---")
for k in only_c[:20]:
    print("  %-10s %-42s %s" % (k[0], k[1], c[k]["id"]))
print("--- value diffs, first 25 ---")
for k in diff_val[:25]:
    print("  %-10s %-34s donor=%s || c17=%s" % (k[0], k[1], d[k]["sig"][:90], c[k]["sig"][:90]))
print("\n--- donor total entries with only one value: ", sum(1 for v in d.values() if len(v["vals"]) <= 1))

io.open(r"D:\灵动窗口_5200\work\res_full_diff.txt", "w", encoding="utf-8").write(
    "only in donor:\n" + "".join("  %s/%s %s\n" % (k[0], k[1], d[k]["id"]) for k in only_d) +
    "\nonly in c17:\n" + "".join("  %s/%s %s\n" % (k[0], k[1], c[k]["id"]) for k in only_c) +
    "\nvalue differs:\n" + "".join("  %s/%s donor=%s c17=%s\n" % (k[0], k[1], d[k]["sig"][:200], c[k]["sig"][:200]) for k in diff_val))
print("wrote work\\res_full_diff.txt")
