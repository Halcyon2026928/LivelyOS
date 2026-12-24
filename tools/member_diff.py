# -*- utf-8 -*-
"""对比指定类的成员（方法/字段）在 donor 与 C17 的差异。用法：python member_diff.py <类描述符>"""
import json
import sys

CLS = sys.argv[1]
PATHS = {
    "donor_oplus": r"D:\灵动窗口_5200\scan\donor_oplus_services.jsonl",
    "c17_oplus": r"D:\灵动窗口_5200\scan\c17_oplus_services.jsonl",
    "donor_services": r"D:\灵动窗口_5200\scan\donor_services.jsonl",
    "c17_services": r"D:\灵动窗口_5200\scan\c17_services.jsonl",
}


def get(name, cls):
    for line in open(PATHS[name], encoding="utf-8"):
        d = json.loads(line)
        if d["c"] == cls:
            return d
    return None


don = get("donor_oplus", CLS) or get("donor_services", CLS)
c17 = get("c17_oplus", CLS) or get("c17_services", CLS)
print("class:", CLS, "| donor:", bool(don), "| c17:", bool(c17))
if not don or not c17:
    sys.exit(0)

dm, cm = set(don.get("m", [])), set(c17.get("m", []))
df, cf = set(don.get("f", [])), set(c17.get("f", []))
print("methods donor=%d c17=%d | fields donor=%d c17=%d" % (len(dm), len(cm), len(df), len(cf)))
miss_m = sorted(dm - cm)
miss_f = sorted(df - cf)
print("缺方法:", len(miss_m))
for m in miss_m:
    print("   ", m)
print("缺字段:", len(miss_f))
for f in miss_f:
    print("   ", f)
