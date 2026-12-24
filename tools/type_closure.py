# -*- utf-8 -*-
"""类型级闭包检查：注入 dex 引用的类型，是否都能在 C17 运行时 classpath 里找到。"""
import sys
sys.path.insert(0, r"D:\灵动窗口_5200\tools")
from dexdump import Dex, iter_dex


def types_of(path):
    s = set()
    for _n, data in iter_dex(path):
        if len(data) < 0x70:
            continue
        d = Dex(data)
        for i in range(d.t_size):
            s.add(d.type(i))
    return s


def class_names(path):
    import struct
    s = set()
    for _n, data in iter_dex(path):
        if len(data) < 0x70:
            continue
        d = Dex(data)
        for i in range(d.c_size):
            base = d.c_off + i * 32
            s.add(d.type(struct.unpack_from("<I", data, base)[0]))
    return s


if __name__ == "__main__":
    inj = r"D:\灵动窗口_5200\work\out\flexwin_classes4.dex"
    inj_t = types_of(inj)
    inj_c = class_names(inj)

    runtime = set()
    for p in [
        r"D:\灵动窗口_5200\out\oplus-services_new.jar",
        r"D:\灵动窗口_5200\out\services.jar",
        r"D:\灵动窗口_5200\baseline\c17\framework.jar",
        r"D:\灵动窗口_5200\baseline\c17\oplus-framework.jar",
    ]:
        runtime |= types_of(p)

    missing = sorted(t for t in inj_t - runtime if t.startswith("L"))
    print("injected types:", len(inj_t), " classes:", len(inj_c))
    print("unresolved types:", len(missing))
    for t in missing:
        print("  ", t)
