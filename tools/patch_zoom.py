# -*- coding: utf-8 -*-
"""给 C17 OplusZoomSettingsObserver 补 Lively 开关方法/字段/初始化。"""
import json
import re

DONOR = r"D:\灵动窗口_5200\work\donor_zoom\com\android\server\wm\OplusZoomSettingsObserver.smali"
TARGET = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\OplusZoomSettingsObserver.smali"
CLOSURE = r"D:\灵动窗口_5200\work\zoom_closure.json"
CLS = "Lcom/android/server/wm/OplusZoomSettingsObserver;"

FIELDS = [
    '.field private mLivelyRun:Ljava/util/HashMap;',
    '.field private mLivelyRunSupport:Ljava/lang/Boolean;',
]

HELPER = """
.method private flexwinInitLivelyFields()V
    .registers 2

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/OplusZoomSettingsObserver;->mLivelyRun:Ljava/util/HashMap;

    const/4 v0, 0x0

    iput-object v0, p0, Lcom/android/server/wm/OplusZoomSettingsObserver;->mLivelyRunSupport:Ljava/lang/Boolean;

    return-void
.end method
"""

METHOD_RE = re.compile(r"^\.method (.+)$")


def parse_methods(lines):
    out = []
    i, n = 0, len(lines)
    while i < n:
        m = METHOD_RE.match(lines[i])
        if not m:
            i += 1
            continue
        start = i
        j = i + 1
        while j < n and not lines[j].startswith(".end method"):
            j += 1
        head = m.group(1).strip()
        if head.startswith("public "):
            head = head[7:]
        elif head.startswith("private "):
            head = head[8:]
        name, rest = head.split("(", 1)
        name = name.strip()
        if name.startswith("static "):
            name = name[7:].strip()
        if name.startswith("constructor "):
            name = name[len("constructor "):].strip()
        out.append((start, j, name, "(" + rest, lines[start : j + 1]))
        i = j + 1
    return out


def main():
    donor = open(DONOR, encoding="utf-8").read().split("\n")
    tgt = open(TARGET, encoding="utf-8").read().split("\n")
    chosen = json.load(open(CLOSURE, encoding="utf-8"))["chosen"]

    dmap = {}
    for s, e, n, sig, blk in parse_methods(donor):
        dmap[(n, sig)] = blk
    tnames = {(n, sig) for s, e, n, sig, b in parse_methods(tgt)}

    add, skip = [], []
    for key in chosen:
        n, sig = key.split(":", 1)
        n = n.strip()
        if (n, sig) in tnames:
            skip.append(key)
        elif (n, sig) in dmap:
            add.append(dmap[(n, sig)])
        else:
            raise SystemExit("donor missing " + key)
    print("chosen=%d add=%d skip=%d" % (len(chosen), len(add), len(skip)))
    for k in skip:
        print("  skip(exists):", k)

    # 字段
    ci = next(i for i, l in enumerate(tgt) if l.startswith(".method static constructor <clinit>"))
    tgt[ci:ci] = FIELDS + [""]

    # 构造器末尾插初始化
    ms = parse_methods(tgt)
    for s, e, n, sig, blk in ms:
        if (n, sig) == ("<init>", "()V"):
            last = max(k for k in range(s, e) if tgt[k].strip() == "return-void")
            tgt[last:last] = ["", "    invoke-virtual {p0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->flexwinInitLivelyFields()V", ""]
            break

    tgt += HELPER.strip("\n").split("\n")
    for blk in add:
        tgt += blk
    tgt.append("")
    open(TARGET, "w", encoding="utf-8").write("\n".join(tgt))
    print("写回", TARGET, "行数", len(tgt))


if __name__ == "__main__":
    main()
