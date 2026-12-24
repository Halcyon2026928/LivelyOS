# -*- coding: utf-8 -*-
"""独立 DEX 解析器：只读 class_defs / method_ids / field_ids / proto_ids。

不依赖 androguard / baksmali，用于大 jar 的快速类-方法清单抽取。
输出单位：每个 class 一条记录（描述符、方法签名、字段）。
"""
import struct
import zipfile
import sys
import json
import os


def _uleb(d, p):
    r = 0
    shift = 0
    while True:
        b = d[p]
        p += 1
        r |= (b & 0x7F) << shift
        if not (b & 0x80):
            return r, p
        shift += 7


class Dex:
    __slots__ = ("d", "s_off", "s_size", "t_off", "t_size", "p_off", "p_size",
                 "m_off", "m_size", "f_off", "f_size", "c_off", "c_size", "_str")

    def __init__(self, data):
        self.d = data
        self.s_size, self.s_off = struct.unpack_from("<II", data, 0x38)
        self.t_size, self.t_off = struct.unpack_from("<II", data, 0x40)
        self.p_size, self.p_off = struct.unpack_from("<II", data, 0x48)
        self.f_size, self.f_off = struct.unpack_from("<II", data, 0x50)
        self.m_size, self.m_off = struct.unpack_from("<II", data, 0x58)
        self.c_size, self.c_off = struct.unpack_from("<II", data, 0x60)
        self._str = {}

    def string(self, idx):
        s = self._str.get(idx)
        if s is not None:
            return s
        d = self.d
        sid = struct.unpack_from("<I", d, self.s_off + idx * 4)[0]
        _, p = _uleb(d, sid)
        q = p
        while d[q] != 0:
            q += 1
        s = d[p:q].decode("utf-8", "replace")
        self._str[idx] = s
        return s

    def type(self, tidx):
        return self.string(struct.unpack_from("<I", self.d, self.t_off + tidx * 4)[0])

    def proto_sig(self, pidx):
        d = self.d
        base = self.p_off + pidx * 12
        _shorty, ret, params_off = struct.unpack_from("<III", d, base)
        args = []
        if params_off:
            n = struct.unpack_from("<I", d, params_off)[0]
            for k in range(n):
                tidx = struct.unpack_from("<H", d, params_off + 4 + k * 2)[0]
                args.append(self.type(tidx))
        return "(" + "".join(args) + ")" + self.type(ret)

    def method_ref(self, midx):
        mb = self.m_off + midx * 8
        _cidx, pidx = struct.unpack_from("<HH", self.d, mb)
        nidx = struct.unpack_from("<I", self.d, mb + 4)[0]
        return self.string(nidx) + ":" + self.proto_sig(pidx)

    def field_ref(self, fidx):
        fb = self.f_off + fidx * 8
        _cidx, tidx = struct.unpack_from("<HH", self.d, fb)
        nidx = struct.unpack_from("<I", self.d, fb + 4)[0]
        return self.string(nidx) + ":" + self.type(tidx)

    def classes(self):
        d = self.d
        out = []
        for i in range(self.c_size):
            base = self.c_off + i * 32
            class_idx = struct.unpack_from("<I", d, base)[0]
            data_off = struct.unpack_from("<I", d, base + 24)[0]
            desc = self.type(class_idx)
            methods = []
            fields = []
            if data_off:
                p = data_off
                sf, p = _uleb(d, p)
                inf, p = _uleb(d, p)
                dm, p = _uleb(d, p)
                vm, p = _uleb(d, p)
                for cnt in (sf, inf):
                    fidx = 0
                    for _ in range(cnt):
                        diff, p = _uleb(d, p)
                        _acc, p = _uleb(d, p)
                        fidx += diff
                        fields.append(self.field_ref(fidx))
                for cnt in (dm, vm):
                    midx = 0
                    for _ in range(cnt):
                        diff, p = _uleb(d, p)
                        _acc, p = _uleb(d, p)
                        _code, p = _uleb(d, p)
                        midx += diff
                        methods.append(self.method_ref(midx))
            out.append({"c": desc, "m": methods, "f": fields})
        return out


def iter_dex(archive):
    """按 zip 顺序返回 (name, bytes)；支持 .dex 单文件。"""
    if archive.lower().endswith(".dex"):
        with open(archive, "rb") as f:
            yield os.path.basename(archive), f.read()
        return
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if n.endswith(".dex"):
                yield n, z.read(n)


def dump(archive, fh):
    total = 0
    for _n, data in iter_dex(archive):
        if len(data) < 0x70:
            continue
        dex = Dex(data)
        for rec in dex.classes():
            total += 1
            fh.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")
    return total


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2]
    with open(dst, "w", encoding="utf-8") as fh:
        n = dump(src, fh)
    print(f"{src} -> {dst} classes={n}")
