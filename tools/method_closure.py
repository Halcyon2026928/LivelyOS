# -*- coding: utf-8 -*-
"""方法级闭包：从 donor 类 smali 中，按被注入类实际引用的方法出发，
补齐 donor 方法体内部对同类的其它 donor-only 方法的调用。

用法：python method_closure.py <donor_smali_file> <c17_jsonl> <class_desc> <seed_list_file> <out_json>
"""
import json
import re
import sys

METHOD_START = re.compile(r"^\.method (.+)$")
REF = re.compile(r"L([A-Za-z0-9_$/]+);->([A-Za-z0-9_$<>]+):?(\(([^)]*)\)([^\s,]+)|[A-Za-z0-9_$\[\]/;]+)")


def split_methods(text):
    blocks = {}
    lines = text.splitlines()
    cur_hdr = None
    cur_buf = []
    for line in lines:
        if line.startswith(".method "):
            cur_hdr = line[len(".method "):].strip()
            cur_buf = [line]
        elif line.strip() == ".end method" and cur_hdr is not None:
            cur_buf.append(line)
            blocks[normalize(cur_hdr)] = "\n".join(cur_buf)
            cur_hdr = None
        elif cur_hdr is not None:
            cur_buf.append(line)
    return blocks


def normalize(hdr):
    """把 '.method public static foo(II)Z' 归一成 'foo:(II)Z'。"""
    m = re.search(r"(<init>|<clinit>|[A-Za-z0-9_$<>\-]+)\(([^)]*)\)([^ ]+)$", hdr)
    if not m:
        return hdr
    return m.group(1) + ":(" + m.group(2) + ")" + m.group(3)


def main(donor_file, c17_jsonl, class_desc, seed_file, out_json):
    text = open(donor_file, encoding="utf-8").read()
    blocks = split_methods(text)
    target = {json.loads(l)["c"]: json.loads(l) for l in open(c17_jsonl, encoding="utf-8")}[class_desc]
    existing = set(target["m"]) | {m.split(":")[0] + ":" for m in []}
    seeds = [s.strip() for s in open(seed_file, encoding="utf-8").read().replace(",", "\n").split() if s.strip()]

    # 种子允许只给方法名：匹配 donor 里所有同名重载
    chosen = set()
    for s in seeds:
        if "(" in s:
            if s in blocks and s not in existing:
                chosen.add(s)
        else:
            for k in blocks:
                if k.split(":")[0] == s and k not in existing:
                    chosen.add(k)

    cls_short = class_desc[1:-1]
    changed = True
    rounds = 0
    while changed:
        changed = False
        rounds += 1
        for k in list(chosen):
            for m in REF.finditer(blocks[k]):
                if m.group(1) != cls_short or m.group(4) is None:
                    continue
                ref = m.group(2) + ":(" + m.group(4) + ")" + m.group(5)
                if ref in existing or ref in chosen:
                    continue
                if ref in blocks:
                    chosen.add(ref)
                    changed = True
    missing_fields = sorted(f for f in target["f"] if False)  # 占位
    unresolved = []
    for k in chosen:
        for m in REF.finditer(blocks[k]):
            if m.group(4) is None:
                continue
            if m.group(1) == cls_short:
                ref = m.group(2) + ":(" + m.group(4) + ")" + m.group(5)
                if ref not in existing and ref not in chosen:
                    unresolved.append(ref)

    result = {
        "class": class_desc,
        "rounds": rounds,
        "seeds": len(seeds),
        "chosen": sorted(chosen),
        "unresolved": sorted(set(unresolved)),
    }
    open(out_json, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=1))
    print(f"chosen={len(chosen)} rounds={rounds} unresolved={len(set(unresolved))} -> {out_json}")
    for x in sorted(set(unresolved)):
        print("  UNRESOLVED", x)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
