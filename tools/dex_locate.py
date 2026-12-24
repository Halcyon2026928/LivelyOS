import struct

p = r'D:\灵动窗口_5200\work\target_classes3.dex'
d = open(p, 'rb').read()

def u4(o): return struct.unpack_from('<I', d, o)[0]
def u2(o): return struct.unpack_from('<H', d, o)[0]

map_off = u4(0x34)
n = u4(map_off)
secs = []
for i in range(n):
    off = map_off + 4 + i * 12
    t = u2(off); size = u4(off + 4); o = u4(off + 8)
    secs.append((t, size, o))

names = {0x0000:'header',0x0001:'string_id',0x0002:'type_id',0x0003:'proto_id',0x0004:'field_id',
         0x0005:'method_id',0x0006:'class_def',0x0007:'call_site_id',0x0008:'method_handle',
         0x1000:'map_list',0x1001:'type_list',0x1002:'annotation_set_ref_list',0x1003:'annotation_set_item',
         0x2000:'class_data',0x2001:'code',0x2002:'string_data',0x2003:'debug_info',0x2004:'annotation',
         0x2005:'encoded_array',0x2006:'annotations_directory'}

def find(o):
    best = None
    for t, size, off in secs:
        if off <= o:
            if best is None or off > best[2]:
                best = (t, size, off)
    return best

for target in (6318538, 6318562, 7257342, 7257422):
    t, size, off = find(target)
    print(target, '->', names.get(t, hex(t)), 'section_off=%d delta=%d' % (off, target - off))
print()
for t, size, off in sorted(secs, key=lambda x: x[2]):
    print('%-28s size=%-7d off=%d' % (names.get(t, hex(t)), size, off))
