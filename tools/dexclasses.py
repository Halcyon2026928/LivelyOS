# -*- coding: utf-8 -*-
"""极简 dex 解析：读 class_defs 的类描述符列表，用于对比两个 dex 的类集合。"""
import struct
import sys


def read_uleb(buf, off):
    res = 0
    shift = 0
    while True:
        b = buf[off]
        off += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            break
        shift += 7
    return res, off


def classes(path):
    d = open(path, 'rb').read()
    string_ids_size, string_ids_off = struct.unpack_from('<II', d, 0x38)
    type_ids_size, type_ids_off = struct.unpack_from('<II', d, 0x40)
    class_defs_size, class_defs_off = struct.unpack_from('<II', d, 0x60)

    def string_at(idx):
        off, = struct.unpack_from('<I', d, string_ids_off + idx * 4)
        n, p = read_uleb(d, off)
        return d[p:p + n].decode('utf-8', 'replace')

    types = []
    for i in range(type_ids_size):
        sidx, = struct.unpack_from('<I', d, type_ids_off + i * 4)
        types.append(string_at(sidx))

    out = []
    for i in range(class_defs_size):
        tidx, = struct.unpack_from('<I', d, class_defs_off + i * 32)
        out.append(types[tidx])
    return out


a = classes(sys.argv[1])
b = classes(sys.argv[2])
print('A=%d B=%d' % (len(a), len(b)))
sa, sb = set(a), set(b)
only_a = sorted(sa - sb)
only_b = sorted(sb - sa)
print('only A: %d %s' % (len(only_a), only_a[:10]))
print('only B: %d %s' % (len(only_b), only_b[:10]))
print('same set' if not only_a and not only_b else 'DIFFERENT')
