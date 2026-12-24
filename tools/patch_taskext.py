# -*- utf-8 -*-
"""给 C17 TaskExtImpl 补 8 个 Lively 方法 + 4 个字段。"""
import json
import re

DONOR = r"D:\灵动窗口_5200\work\donor_taskext\com\android\server\wm\TaskExtImpl.smali"
TARGET = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\TaskExtImpl.smali"
CLOSURE = r"D:\灵动窗口_5200\work\te_closure.json"

FIELDS = [
    ".field private mIsFlexibleTaskLivlyMaximizing:Z",
    ".field private volatile mLively:Z",
    ".field private mLivelyLeash:Landroid/view/SurfaceControl;",
    ".field private mLivelySnapShot:Landroid/view/SurfaceControl;",
]


def methods(lines):
    out = {}
    i, n = 0, len(lines)
    while i < n:
        m = re.match(r"^\.method (.+)$", lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < n and lines[j].strip() != ".end method":
            j += 1
        head = m.group(1).strip()
        head = re.sub(r"^(public|private|protected)\s+", "", head)
        name, rest = head.split("(", 1)
        out[(name.strip(), "(" + rest)] = lines[i : j + 1]
        i = j + 1
    return out


def main():
    don = methods(open(DONOR, encoding="utf-8").read().split("\n"))
    tgt = open(TARGET, encoding="utf-8").read().split("\n")
    have = methods(tgt)
    chosen = [k.split(":", 1) for k in json.load(open(CLOSURE, encoding="utf-8"))["chosen"]]

    add, skip = [], []
    for n, s in chosen:
        key = (n.strip(), s)
        if key in have:
            skip.append(key)
        elif key in don:
            add.append(don[key])
        else:
            raise SystemExit("donor missing %s" % (key,))
    print("chosen=%d add=%d skip=%d" % (len(chosen), len(add), len(skip)))

    ci = next(i for i, l in enumerate(tgt) if l.startswith(".method static constructor <clinit>"))
    tgt[ci:ci] = FIELDS + [""]

    tgt.append("")
    for blk in add:
        tgt += blk
        tgt.append("")
    while tgt and tgt[-1] == "":
        tgt.pop()
    tgt.append("")
    open(TARGET, "w", encoding="utf-8").write("\n".join(tgt))
    print("写回 行数=%d" % len(tgt))


if __name__ == "__main__":
    main()
