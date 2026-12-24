# -*- coding: utf-8 -*-
"""计算 donor → C17 注入依赖闭包，并核对成员可解析性。

规则：
1. 种子 = donor 中 C17 缺失的 Lively 类；
2. 反编译种子类 smali，收集类型/方法/字段引用；
3. 引用到 donor 有、C17 全无的类 → 加入闭包（继续反编译）；
4. 引用到"两边都有"的类的成员 → 核对 C17 是否存在同名同签名成员，缺失记入 unresolved。
"""
import json
import os
import re
import subprocess
import sys

BAKSMALI = r"D:\灵动窗口ksu模块\tools\baksmali-3.0.10-fat.jar"
TYPE_REF = re.compile(r"L([A-Za-z0-9_$/]+);")
MEMBER_REF = re.compile(r"L([A-Za-z0-9_$/]+);->([A-Za-z0-9_$<>]+):?(\(([^)]*)\)([^\s,;]+)|[A-Za-z0-9_$\[\]/;]+)")


def load_jsonl(path):
    d = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            d[r["c"]] = {"m": set(r["m"]), "f": set(r["f"])}
    return d


def disassemble(dex_dir, out_dir, classes):
    class_lists = {}
    for n in os.listdir(dex_dir):
        if n.endswith(".dex"):
            lst = subprocess.run(["java", "-jar", BAKSMALI, "list", "classes", os.path.join(dex_dir, n)],
                                 capture_output=True, text=True, encoding="utf-8").stdout.split()
            class_lists[n] = set(lst)
    done = 0
    for n, names in class_lists.items():
        sel = [c for c in classes if c in names]
        if not sel:
            continue
        subprocess.run(["java", "-jar", BAKSMALI, "d", "--classes", ",".join(sel), "-o", out_dir,
                        os.path.join(dex_dir, n)], check=False, capture_output=True, text=True)
        done += len(sel)
    return done


def scan_smali(smali_dir):
    """返回 (refs_types, refs_members)，成员形式 'Lcls;->name:(args)ret' 或 'Lcls;->field:T'。"""
    types = set()
    members = set()
    for root, _dirs, files in os.walk(smali_dir):
        for f in files:
            if not f.endswith(".smali"):
                continue
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            for m in MEMBER_REF.finditer(text):
                cls, name = m.group(1), m.group(2)
                args, ret, whole = m.group(4), m.group(5), m.group(3)
                if args is not None:
                    members.add((cls, name, "(" + args + ")" + ret))
                else:
                    members.add((cls, name, whole))
            for t in TYPE_REF.finditer(text):
                types.add(t.group(1))
    return types, members


def main(seed_file, donor_jsonl, target_jsonls, dex_dir, out_dir, report_path):
    donor = load_jsonl(donor_jsonl)
    target = {}
    for p in target_jsonls:
        target.update(load_jsonl(p))

    seed = [l.strip() for l in open(seed_file, encoding="utf-8").read().replace(",", "\n").split() if l.strip()]
    closure = set(seed)
    processed = set()
    rounds = 0
    while True:
        pending = [c for c in closure if c not in processed]
        if not pending:
            break
        rounds += 1
        done = disassemble(dex_dir, out_dir, pending)
        processed.update(pending)
        types, members = scan_smali(out_dir)
        new = set()
        for t in types:
            if t in target or t in closure:
                continue
            if t in donor:
                new.add(t)
        if not new:
            break
        print(f"round {rounds}: disassembled {done}, new deps {len(new)}")
        closure |= new

    types, members = scan_smali(out_dir)
    unresolved = []
    external = []
    for cls, name, sig in sorted(members):
        if cls in closure or cls in donor and cls not in target:
            continue
        tgt = target.get(cls)
        if tgt is None:
            external.append((cls, name, sig))
            continue
        if sig.startswith("("):
            key = name + ":" + sig
            if key not in tgt["m"]:
                unresolved.append((cls, name, sig))
        else:
            if name + ":" + sig not in tgt["f"]:
                unresolved.append((cls, name, sig))

    with open(os.path.join(os.path.dirname(report_path), "closure_classes.txt"), "w", encoding="utf-8") as fh:
        for c in sorted(closure):
            fh.write(c + "\n")

    with open(report_path, "w", encoding="utf-8") as fh:
        fh.write(f"# 依赖闭包报告\n\nseed={len(seed)} closure={len(closure)} rounds={rounds}\n")
        fh.write(f"unresolved_members={len(unresolved)} external_types={len(external)}\n\n")
        fh.write("## closure classes\n")
        for c in sorted(closure):
            fh.write("  " + c + "\n")
        fh.write("\n## unresolved members（目标类缺该方法/字段，需插桩补）\n")
        for cls, name, sig in unresolved:
            fh.write(f"  L{cls};->{name}{sig}\n")
        fh.write("\n## external types（两边都没有）\n")
        for cls, name, sig in external:
            fh.write(f"  L{cls};->{name}{sig}\n")

    print(f"closure={len(closure)} unresolved={len(unresolved)} external={len(external)} -> {report_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split("|"), sys.argv[4], sys.argv[5], sys.argv[6])
