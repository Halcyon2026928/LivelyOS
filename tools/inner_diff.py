# -*- coding: utf-8 -*-
"""列出某外部类所有嵌套类在 donor / C17 的差异。用法：python inner_diff.py <outer_desc>"""
import json
import sys

OUTER = sys.argv[1]


def load(n):
    p = "D:/灵动窗口_5200/scan/" + n + ".jsonl"
    return {json.loads(l)["c"]: json.loads(l) for l in open(p, encoding="utf-8")}


def main():
    don = load("donor_oplus_services")
    c17 = load("c17_oplus_services")
    base = OUTER.rstrip(";")
    don_sub = sorted(c for c in don if c.startswith(base + "$"))
    print("donor inner:", len(don_sub))
    for c in don_sub:
        tag = "OK " if c in c17 else "MISS"
        print(" ", tag, c)
    c17_sub = sorted(c for c in c17 if c.startswith(base + "$"))
    print("c17 inner:", len(c17_sub))


if __name__ == "__main__":
    main()
