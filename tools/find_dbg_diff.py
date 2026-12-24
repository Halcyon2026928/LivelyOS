import struct

A = open(r'D:\灵动窗口_5200\work\target_classes3.dex', 'rb').read()
B = open(r'D:\灵动窗口_5200\work\out\classes3_new.dex', 'rb').read()

def u4(b, o): return struct.unpack_from('<I', b, o)[0]
def u2(b, o): return struct.unpack_from('<H', b, o)[0]

def uleb(b, o):
    r = 0; sh = 0
    while True:
        x = b[o]; o += 1
        r |= (x & 0x7f) << sh
        if not (x & 0x80): break
        sh += 7
    return r, o

m = u4(A, 0x34); n = u4(A, m); s = {}
for i in range(n):
    off = m + 4 + i * 12
    s[u2(A, off)] = (u4(A, off + 4), u4(A, off + 8))

code_n, code_off = s[0x2001]
dbg_n, dbg_off = s[0x2003]
string_off = s[0x0001][1]
type_off = s[0x0002][1]
class_off = s[0x0006][1]
class_n = s[0x0006][0]
method_off = s[0x0005][1]

def str_at(sidx):
    off = u4(A, string_off + sidx * 4)
    l, off = uleb(A, off)
    return A[off:off + l].decode('utf-8', 'ignore')

def type_name(tidx):
    return str_at(u4(A, type_off + tidx * 4))

name_of = {}
for ci in range(class_n):
    base = class_off + ci * 32
    cdo = u4(A, base + 24)
    if cdo == 0: continue
    cn = type_name(u4(A, base))
    p = cdo
    sf, p = uleb(A, p); inf, p = uleb(A, p); dm, p = uleb(A, p); vm, p = uleb(A, p)
    for _ in range(sf): _, p = uleb(A, p); _, p = uleb(A, p)
    for _ in range(inf): _, p = uleb(A, p); _, p = uleb(A, p)
    idx = 0
    for _ in range(dm):
        d, p = uleb(A, p); idx += d
        acc, p = uleb(A, p)
        co, p = uleb(A, p)
        if co:
            mid = u4(A, method_off + idx * 8 + 4)
            name_of[co] = (cn, str_at(mid))
    idx = 0
    for _ in range(vm):
        d, p = uleb(A, p); idx += d
        acc, p = uleb(A, p)
        co, p = uleb(A, p)
        if co:
            mid = u4(A, method_off + idx * 8 + 4)
            name_of[co] = (cn, str_at(mid))

# 收集 code items
p = code_off
items = []
for i in range(code_n):
    dbg = u4(A, p + 8)
    size = u4(A, p + 12)
    items.append((dbg, p))
    p += 16 + size * 2

TARGET = 4867613
cand = [x for x in items if x[0] and x[0] <= TARGET]
cand.sort()
d, co = cand[-1]
nxt = min([x[0] for x in items if x[0] > d] or [dbg_off + dbg_n])
print('debug item at', d, 'next', nxt, '->', name_of.get(co))
print('A:', A[d:nxt].hex())
print('B:', B[d:nxt].hex())
print('size A/B', nxt - d, len(B[d:nxt]))
