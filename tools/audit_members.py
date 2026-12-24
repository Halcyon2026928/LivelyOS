# -*- coding: utf-8 -*-
"""静态成员审计：检查 oplus-services/service 类之间引用到的字段/方法是否真的存在。
只报「目标类存在、但成员不存在」的情况（这正是上机 NoSuchMethod/NoSuchField 的来源）。
"""
import io, json, os, re, collections

ROOT = r"D:\灵动窗口_5200\work"
TREES = [os.path.join(ROOT, "c17_smali3"), os.path.join(ROOT, "c17_services_smali4")]
JSONL = r"D:\灵动窗口_5200\work\out\flexwin_classes4.jsonl"

CLS_RE = re.compile(r"^\.class\s+.*?L([\w/$]+);")
FIELD_RE = re.compile(r"^\.field\s+(?:public |private |protected |static |final |volatile |synthetic |transient |enum )*([\w$]+):([^\s=]+)")
METH_RE = re.compile(r"^\.method\s+(?:public |private |protected |static |final |synthetic |bridge |varargs |constructor |declared-synchronized |synchronized )*([\w$<>\-]+)\(([^)]*)\)([^\s]+)")
REF_RE = re.compile(r"L([\w/$]+);->([\w$<>]+):((?:\([^)]*\)[^\s,;]+)|[^\s,;]+)")

def scan(tree):
    idx = {}
    files = []
    for root, _, fs in os.walk(tree):
        for f in fs:
            if f.endswith(".smali"):
                files.append(os.path.join(root, f))
    for p in files:
        text = io.open(p, encoding="utf-8", errors="ignore").read()
        m = CLS_RE.match(text.splitlines()[0]) or CLS_RE.search(text[:200])
        if not m:
            continue
        cls = "L" + m.group(1) + ";"
        fields, meths = set(), set()
        for line in text.splitlines():
            fm = FIELD_RE.match(line)
            if fm:
                fields.add(fm.group(1) + ":" + fm.group(2))
                continue
            mm = METH_RE.match(line)
            if mm:
                meths.add(mm.group(1) + ":(" + mm.group(2) + ")" + mm.group(3))
        idx[cls] = (fields, meths, p)
    return idx

index = {}
for t in TREES:
    index.update(scan(t))

# classes4 注入类也算“存在”
inj = {}
for line in io.open(JSONL, encoding="utf-8"):
    if not line.strip():
        continue
    d = json.loads(line)
    inj[d["c"]] = (set(d.get("f", [])), set(d["m"]))

missing = collections.Counter()
where = collections.defaultdict(set)

for tree in TREES:
    for root, _, fs in os.walk(tree):
        for f in fs:
            if not f.endswith(".smali"):
                continue
            p = os.path.join(root, f)
            text = io.open(p, encoding="utf-8", errors="ignore").read()
            cur = None
            for line in text.splitlines():
                mm = METH_RE.match(line)
                if mm:
                    cur = mm.group(1) + ":(" + mm.group(2) + ")" + mm.group(3)
                for r in REF_RE.finditer(line):
                    cls, name, desc = "L" + r.group(1) + ";", r.group(2), r.group(3)
                    if cls not in index and cls not in inj:
                        continue
                    if desc.startswith("("):
                        key = name + ":" + desc
                        pool = index.get(cls, (set(), set()))[1] if cls in index else inj[cls][1]
                    else:
                        key = name + ":" + desc
                        pool = index.get(cls, (set(), set()))[0] if cls in index else inj[cls][0]
                    if key in pool:
                        continue
                    # 父类继承的情况无法静态判定，先记录
                    missing[(cls, key)] += 1
                    where[(cls, key)].add(os.path.basename(p) + " :: " + str(cur))

print("indexed classes:", len(index), "injected:", len(inj))
print("suspicious refs:", len(missing))
for (cls, key), n in missing.most_common(60):
    print("%-70s %-45s x%d  <- %s" % (cls, key, n, sorted(where[(cls, key)])[0]))
