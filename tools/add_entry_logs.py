# -*- utf-8 -*-
"""在指定方法入口插一条 FlexWin 日志（bump .registers +2，用新增的高位本地寄存器，避免碰原逻辑）。"""
import re
import sys

LOG = "    const-string v{a}, \"FlexWin\"\n\n    const-string v{b}, \"{msg}\"\n\n    invoke-static {{v{a}, v{b}}}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n"


def count_params(sig):
    desc = sig.split("(", 1)[1]
    desc = desc[: desc.rindex(")")]
    i, n = 0, 0
    while i < len(desc):
        c = desc[i]
        if c == "[":
            i += 1
            while desc[i] == "[":
                i += 1
            i += 1
            n += 1
        elif c == "L":
            i = desc.index(";", i) + 1
            n += 1
        else:
            i += 1
            n += 1
    return n


def patch(path, method_prefix, msg):
    lines = open(path, encoding="utf-8").read().split("\n")
    start = None
    for k, l in enumerate(lines):
        if l.startswith(".method") and method_prefix in l:
            start = k
            break
    if start is None:
        raise SystemExit("method not found: %s" % method_prefix)

    # 方法签名
    sig = lines[start].split(".method", 1)[1].strip()
    params = count_params(sig)

    # .registers / .locals
    reg_k = start + 1
    while reg_k < len(lines):
        s = lines[reg_k].strip()
        if s.startswith(".registers") or s.startswith(".locals"):
            break
        reg_k += 1
    if reg_k >= len(lines):
        raise SystemExit("no register directive: %s" % method_prefix)
    kind, num = lines[reg_k].split(None, 1)
    total = int(num)
    if kind == ".registers":
        locals_old = total - params
        lines[reg_k] = "    .registers %d" % (total + 2)
    else:
        locals_old = total
        lines[reg_k] = "    .locals %d" % (total + 2)

    # 插到第一条指令之前（跳过 .param / .annotation / .local / 空行 / .line）
    ins = reg_k + 1
    directive_ok = (".param", ".annotation", ".end annotation", ".local", ".end local", "#")
    while ins < len(lines):
        s = lines[ins].strip()
        if s == "" or s.startswith(".line") or s.startswith(directive_ok):
            ins += 1
            continue
        break

    log = LOG.format(a=locals_old, b=locals_old + 1, msg=msg)
    lines[ins:ins] = [x for x in log.split("\n") if x != ""] + [""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    print("%s  %s  params=%d locals_old=%d" % (path.split("\\")[-1], sig, params, locals_old))


if __name__ == "__main__":
    base = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
    patch(base + r"\FlexibleWindowManagerService.smali", "systemReady()V", "FlexibleWindowManagerService.systemReady: entry")
    patch(base + r"\FlexibleTaskController.smali", "systemReady(Z)V", "FlexibleTaskController.systemReady: entry")
    patch(base + r"\FloatHandleController.smali", "init(Landroid/content/Context;", "FloatHandleController.init: entry")
