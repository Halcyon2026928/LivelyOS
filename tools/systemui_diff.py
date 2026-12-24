# -*- coding: utf-8 -*-
"""SystemUI 侧 Lively 成员级差异（donor realme UI 7 vs C17）。"""
import json
import sys

S = "D:/灵动窗口_5200/scan/"
PRE = ("Lcom/oplus/flexibletask", "Lcom/android/wm/shell/flexibletask", "Lcom/android/wm/shell/R$string")


def load(n):
    return {json.loads(l)["c"]: json.loads(l) for l in open(S + n + ".jsonl", encoding="utf-8")}


def main():
    don = load("donor_systemui")
    c17 = load("c17_systemui")
    for c, r in sorted(don.items()):
        if not c.startswith(PRE):
            continue
        ms = [m for m in r["m"] if "ively" in m or "Lively" in m]
        fs = [f for f in r["f"] if "ively" in f or "Lively" in f]
        if not (ms or fs):
            continue
        t = c17.get(c)
        if t is None:
            print("CLASS-MISSING", c)
            for x in ms:
                print("   -m", x)
            for x in fs:
                print("   -f", x)
            continue
        missm = [x for x in ms if x not in t["m"]]
        missf = [x for x in fs if x not in t["f"]]
        if missm or missf:
            print("==", c)
            for x in missm:
                print("   -m", x)
            for x in missf:
                print("   -f", x)


if __name__ == "__main__":
    main()
