import struct

PATH = r'D:\灵动窗口_5200\work\target_classes3.dex'
OTHER = r'D:\灵动窗口_5200\work\out\classes3_new.dex'
d = open(PATH, 'rb').read()
o2 = open(OTHER, 'rb').read()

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

# class_defs -> code_off -> 描述
map_off = u4(d, 0x34)
nmap = u4(d, map_off)
sec = {}
for i in range(nmap):
    off = map_off + 4 + i * 12
    sec[u2(d, off)] = (u4(d, off + 4), u4(d, off + 8))

nclass, class_off = sec[0x0006]
string_n, string_off = sec[0x0001]
type_n, type_off = sec[0x0002]

def type_name(tidx, b=d, so=string_off, to=type_off):
    sidx = u4(b, to + tidx * 4)
    return str_at(b, sidx, so)

def str_at(b, sidx, so):
    off = u4(b, so + sidx * 4)
    l, off = uleb(b, off)
    return b[off:off + l].decode('utf-8', 'ignore')

code_map = {}
for ci in range(nclass):
    base = class_off + ci * 32
    class_data_off = u4(d, base + 24)
    if class_data_off == 0: continue
    t = u4(d, base)
    cname = type_name(t)
    p = class_data_off
    sf, p = uleb(d, p); inf, p = uleb(d, p); dm, p = uleb(d, p); vm, p = uleb(d, p)
    idx = 0
    for _ in range(sf):
        _, p = uleb(d, p); _, p = uleb(d, p)
    for _ in range(inf):
        _, p = uleb(d, p); _, p = uleb(d, p)
    for _ in range(dm):
        idx, p = uleb(d, p)
        acc, p = uleb(d, p)
        code_off, p = uleb(d, p)
        if code_off: code_map[code_off] = (cname, 'direct#%d' % idx)
    idx = 0
    for _ in range(vm):
        idx, p = uleb(d, p)
        acc, p = uleb(d, p)
        code_off, p = uleb(d, p)
        if code_off: code_map[code_off] = (cname, 'virtual#%d' % idx)

# 找包含目标偏移的 code_item
targets = [6318538, 6318562, 7257342, 7257422]
hits = []
keys = sorted(code_map)
for k in keys:
    if k <= 6318538 and k > 5944892 and (not hits or hits[-1][0] != k):
        pass
# 用近似：遍历全部 code_off 找最大 <= target
def owner(t):
    best = None
    for k in keys:
        if k <= t:
            best = k
        else:
            break
    return best

for t in targets:
    k = owner(t)
    print(t, 'owner code_off', k, code_map.get(k), 'delta', t - k)

k = owner(6318538)
insns_size = u4(d, k + 12)
print('insns', insns_size)
# 打印该 code_item 内所有 2 字节 word 与另一个 dex 的差异
base2 = k
for w in range(insns_size):
    off = k + 16 + w * 2
    if d[off:off+2] != o2[off:off+2]:
        print('word', w, 'off', off, d[off:off+2].hex(), o2[off:off+2].hex())

k2 = owner(7257342)
print('second owner', k2, code_map.get(k2))
insns_size2 = u4(d, k2 + 12)
for w in range(insns_size2):
    off = k2 + 16 + w * 2
    if d[off:off+2] != o2[off:off+2]:
        print('word', w, 'off', off, d[off:off+2].hex(), o2[off:off+2].hex())
