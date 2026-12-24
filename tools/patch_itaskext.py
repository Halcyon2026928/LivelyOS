# -*- utf-8 -*-
"""给 C17 的 ITaskExt（interface）补 8 个 Lively default 方法声明。"""
import re

DONOR = r"D:\灵动窗口_5200\work\donor_itaskext\com\android\server\wm\ITaskExt.smali"
TARGET = r"D:\灵动窗口_5200\work\c17_services_smali4\com\android\server\wm\ITaskExt.smali"

NAMES = [
    "getLivelyLeash", "setLivelyLeash", "getLivelySnapShot", "setLivelySnapShot",
    "isFlexibleTaskLivelyMaximizing", "setFlexibleTaskLivelyMaximizing", "isLively", "setLively",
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
        sig = m.group(1).strip()
        name = sig.split(" ", 1)[-1].split("(", 1)[0]
        out[name] = lines[i : j + 1]
        i = j + 1
    return out


def main():
    don = methods(open(DONOR, encoding="utf-8").read().split("\n"))
    tgt = open(TARGET, encoding="utf-8").read().split("\n")
    have = methods(tgt)
    added = []
    for nm in NAMES:
        if nm in have:
            print("skip exists:", nm)
            continue
        added.append(don[nm])
    tgt.append("")
    for blk in added:
        tgt += blk
        tgt.append("")
    # 末尾去掉多余空行后再补一个换行
    while tgt and tgt[-1] == "":
        tgt.pop()
    tgt.append("")
    open(TARGET, "w", encoding="utf-8").write("\n".join(tgt))
    print("added=%d 行数=%d" % (len(added), len(tgt)))


if __name__ == "__main__":
    main()
