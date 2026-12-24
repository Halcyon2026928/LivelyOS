# -*- coding: utf-8 -*-
"""对 dexdump.py 产出的类清单做关键词扫描与 donor/target 差异比对。

用法：
  python scan_report.py <scan_dir> <out_txt>
"""
import json
import os
import re
import sys

# 领域关键词（类名/方法名匹配，大小写不敏感）
CATEGORIES = [
    ("lively",        r"lively"),
    ("floathandle",   r"floathandle"),
    ("flexhandle",    r"flexhandle"),
    ("flexible",      r"flexible"),
    ("float",         r"float"),
    ("dock",          r"dock"),
    ("ball",          r"ball"),
    ("panel",         r"panel"),
    ("miniwindow",    r"mini_?window|miniwindow"),
    ("freeform",      r"freeform"),
    ("snapshot",      r"task_?snapshot|tasksnapshot|snapshot"),
    ("thumbnail",     r"thumbnail"),
    ("keepalive",     r"keepalive|keep_alive"),
    ("adj",           r"\badj\b|oom_?adj|oomadj"),
    ("suspend",       r"suspend"),
]

ARCHIVES = [
    "donor_oplus_services", "donor_services", "donor_framework", "donor_systemui",
    "c17_oplus_services", "c17_services", "c17_framework", "c17_oplus_framework", "c17_systemui",
]

SIDE = {
    "donor_oplus_services": ("donor", "oplus-services.jar"),
    "donor_services": ("donor", "services.jar"),
    "donor_framework": ("donor", "framework.jar"),
    "donor_systemui": ("donor", "SystemUI.apk"),
    "c17_oplus_services": ("c17", "oplus-services.jar"),
    "c17_services": ("c17", "services.jar"),
    "c17_framework": ("c17", "framework.jar"),
    "c17_oplus_framework": ("c17", "oplus-framework.jar"),
    "c17_systemui": ("c17", "SystemUI.apk"),
}


def load(scan_dir, name):
    path = os.path.join(scan_dir, name + ".jsonl")
    if not os.path.exists(path):
        return None
    d = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            d[rec["c"]] = rec
    return d


def cat_of(text):
    low = text.lower()
    for cname, pat in CATEGORIES:
        if re.search(pat, low):
            return cname
    return None


def main(scan_dir, out_txt):
    data = {n: load(scan_dir, n) for n in ARCHIVES}
    data = {k: v for k, v in data.items() if v}
    lines = []
    w = lines.append

    w("# FlexWin 移植扫描报告（从零基线）")
    w("")
    w("## 0. 扫描输入")
    for n, d in data.items():
        side, jar = SIDE[n]
        w(f"- [{side}] {jar:22s} classes={len(d)}")
    w("")

    # 1. 各档案关键词命中统计
    w("## 1. 关键词命中（类名级）")
    hits = {}
    for n, d in data.items():
        for cls in d:
            cat = cat_of(cls)
            if cat:
                hits.setdefault(n, {}).setdefault(cat, []).append(cls)
    for n in [x for x in ARCHIVES if x in data]:
        side, jar = SIDE[n]
        w(f"### [{side}] {jar}")
        for cname, _ in CATEGORIES:
            got = hits.get(n, {}).get(cname, [])
            if got:
                w(f"- {cname}: {len(got)}")
                for c in sorted(got)[:80]:
                    w(f"    {c}")
                if len(got) > 80:
                    w(f"    ... (+{len(got)-80})")
        w("")

    # 2. donor oplus-services 独有类（C17 缺失）
    w("## 2. donor oplus-services 相对 C17 缺失类（需提取注入的候选）")
    donor_o = data.get("donor_oplus_services", {})
    c17_o = data.get("c17_oplus_services", {})
    missing = sorted(set(donor_o) - set(c17_o))
    w(f"- donor={len(donor_o)} c17={len(c17_o)} donor_only={len(missing)}")
    miss_hit = [c for c in missing if cat_of(c)]
    w(f"- 其中关键词命中 {len(miss_hit)} 个：")
    by_cat = {}
    for c in miss_hit:
        by_cat.setdefault(cat_of(c), []).append(c)
    for cname, _ in CATEGORIES:
        got = sorted(by_cat.get(cname, []))
        if got:
            w(f"  [{cname}] {len(got)}")
            for c in got:
                w(f"    {c}")
    w("")

    # 3. donor services 相对 C17 缺失/新增
    w("## 3. donor services / framework 差异（关键词类）")
    for donor_name, c17_name in (("donor_services", "c17_services"), ("donor_framework", "c17_framework")):
        d1 = data.get(donor_name, {})
        d2 = data.get(c17_name, {})
        if not d1 or not d2:
            w(f"- {donor_name}: 数据缺失")
            continue
        miss = sorted(c for c in (set(d1) - set(d2)) if cat_of(c))
        extra = sorted(c for c in (set(d2) - set(d1)) if cat_of(c))
        w(f"### {donor_name}: donor_only={len(set(d1)-set(d2))} c17_only={len(set(d2)-set(d1))}")
        w(f"- donor 独有关键词类 {len(miss)}：")
        for c in miss:
            w(f"    {c}")
        w(f"- C17 独有关键词类 {len(extra)}：")
        for c in extra:
            w(f"    {c}")
        w("")

    # 4. SystemUI 关键词类对照
    w("## 4. SystemUI（donor vs C17）")
    ds = data.get("donor_systemui", {})
    cs = data.get("c17_systemui", {})
    if ds and cs:
        w(f"- donor classes={len(ds)} c17 classes={len(cs)} donor_only={len(set(ds)-set(cs))}")
        miss = sorted(c for c in (set(ds) - set(cs)) if cat_of(c))
        w(f"- donor 独有关键词类 {len(miss)}：")
        for c in miss:
            w(f"    {c}")
        w("")
        w("- C17 SystemUI 命中关键词的类：")
        for c in sorted(cs):
            if cat_of(c):
                w(f"    [{cat_of(c)}] {c}")
        w("")
        w("- donor SystemUI 命中关键词的类：")
        for c in sorted(ds):
            if cat_of(c):
                w(f"    [{cat_of(c)}] {c}")

    text = "\n".join(lines)
    with open(out_txt, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {out_txt} lines={len(lines)}")
    print(text[:3000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
