# -*- utf-8 -*-
"""扫描 smali 类：检测在同类内用 invoke-virtual/invoke-super/invoke-interface 调用 private 方法（ART VerifyError 来源）。
用法: python check_private_calls.py <smali根目录或文件...>"""
import os
import re
import sys

METHOD_RE = re.compile(r"^\.method\s+(.+)$")
CALL_RE = re.compile(r"invoke-(virtual|super|interface|static|direct)[^\n]*?L([\w/$]+);->([\w$<>]+)\(([^)]*)\)")


def scan_file(path):
    lines = open(path, encoding="utf-8", errors="ignore").read().split("\n")
    cls = None
    private = set()
    for l in lines:
        m = re.match(r"^\.class.*?(L[\w/$]+;)", l)
        if m and cls is None:
            cls = m.group(1)
        mm = METHOD_RE.match(l)
        if mm and "private" in mm.group(1) and "constructor" not in mm.group(1):
            sig = mm.group(1).split(" ", 1)[-1] if " " in mm.group(1) else mm.group(1)
            private.add(sig.strip())
    if not cls:
        return []
    bad = []
    self_desc = cls[1:-1]
    for i, l in enumerate(lines, 1):
        c = CALL_RE.search(l)
        if not c:
            continue
        kind, owner, name, args = c.groups()
        if kind in ("static", "direct"):
            continue
        if owner != self_desc:
            continue
        head = "%s(%s" % (name, args)
        for sig in private:
            if sig.startswith(head):
                bad.append((i, l.strip(), sig))
                break
    return bad


def main():
    targets = sys.argv[1:]
    files = []
    for t in targets:
        if os.path.isdir(t):
            for dp, dn, fn in os.walk(t):
                files += [os.path.join(dp, f) for f in fn if f.endswith(".smali")]
        else:
            files.append(t)
    total = 0
    for f in files:
        for ln, text, sig in scan_file(f):
            total += 1
            print("%s:%d  %s   [private: %s]" % (os.path.basename(f), ln, text, sig))
    print("files=%d problems=%d" % (len(files), total))


if __name__ == "__main__":
    main()
