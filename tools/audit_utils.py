# -*- coding: utf-8 -*-
"""针对工具类做定点成员审计（不考虑继承，工具类基本无继承）"""
import io, json, os, re

ROOT = r"D:\灵动窗口_5200\work"
TREES = [os.path.join(ROOT, "c17_smali3"), os.path.join(ROOT, "c17_services_smali4")]
TARGETS = {
    "Lcom/android/server/wm/FlexibleWindowUtils;",
    "Lcom/android/server/wm/FlexibleWindowUtils-IA;",
    "Lcom/android/server/wm/OplusLivelyFloatConfigHelper;",
}
CLS_RE = re.compile(r"^\.class\s+.*?L([\w/$]+);")
FIELD_RE = re.compile(r"^\.field\s+(?:public |private |protected |static |final |volatile |synthetic |transient |enum )*([\w$]+):([^\s=]+)")
METH_RE = re.compile(r"^\.method\s+(?:public |private |protected |static |final |synthetic |bridge |varargs |constructor |declared-synchronized |synchronized )*([\w$<>\-]+)\(([^)]*)\)([^\s]+)")
REF_RE = re.compile(r"L([\w/$]+);->([\w$<>]+):((?:\([^)]*\)[^\s,;]+)|[^\s,;]+)")

idx = {}
for tree in TREES:
    for root, _, fs in os.walk(tree):
        for f in fs:
            if not f.endswith(".smali"):
                continue
            p = os.path.join(root, f)
            text = io.open(p, encoding="utf-8", errors="ignore").read()
            m = CLS_RE.match(text.splitlines()[0])
            if not m:
                continue
            fields, meths = set(), set()
            for line in text.splitlines():
                fm = FIELD_RE.match(line)
                if fm:
                    fields.add(fm.group(1) + ":" + fm.group(2)); continue
                mm = METH_RE.match(line)
                if mm:
                    meths.add(mm.group(1) + ":(" + mm.group(2) + ")" + mm.group(3))
            idx["L" + m.group(1) + ";"] = (fields, meths)

# 注入类
inj = {}
for line in io.open(r"D:\灵动窗口_5200\work\out\flexwin_classes4.jsonl", encoding="utf-8"):
    if line.strip():
        d = json.loads(line); inj[d["c"]] = (set(d.get("f", [])), set(d["m"]))

miss = {}
for tree in TREES:
    for root, _, fs in os.walk(tree):
        for f in fs:
            if not f.endswith(".smali"):
                continue
            p = os.path.join(root, f)
            for line in io.open(p, encoding="utf-8", errors="ignore"):
                for r in REF_RE.finditer(line):
                    cls = "L" + r.group(1) + ";"
                    if cls not in TARGETS:
                        continue
                    key = r.group(2) + ":" + r.group(3)
                    pool = idx.get(cls) or inj.get(cls)
                    if not pool:
                        miss[(cls, key, "NOSUCHCLASS")] = miss.get((cls, key, "NOSUCHCLASS"), 0) + 1
                        continue
                    ok = key in (pool[1] if r.group(3).startswith("(") else pool[0])
                    if not ok:
                        k = (cls, key, os.path.basename(p))
                        miss[k] = miss.get(k, 0) + 1

print("target classes indexed:", [t for t in TARGETS if t in idx or t in inj])
for k, n in sorted(miss.items()):
    print("%-55s %-50s x%d  <- %s" % (k[0], k[1], n, k[2]))
print("total missing:", len(miss))
