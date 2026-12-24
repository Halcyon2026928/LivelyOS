# -*- coding: utf-8 -*-
import struct, zipfile, os, io, re, collections, json
def dex_classes(data):
    if data[:4]!=b'dex\n': return []
    hdr=struct.unpack_from('<8sI20sIIIIII', data, 0)
    # offsets
    string_ids_size=struct.unpack_from('<I', data, 56)[0]
    string_ids_off =struct.unpack_from('<I', data, 60)[0]
    type_ids_size  =struct.unpack_from('<I', data, 64)[0]
    type_ids_off   =struct.unpack_from('<I', data, 68)[0]
    class_defs_size=struct.unpack_from('<I', data, 96)[0]
    class_defs_off =struct.unpack_from('<I', data, 100)[0]
    # string data offsets
    sids=[struct.unpack_from('<I', data, string_ids_off+4*i)[0] for i in range(string_ids_size)]
    def s(i):
        off=sids[i]
        # uleb128 length then utf8
        p=off; b=data[p]; p+=1
        while b&0x80: b=data[p]; p+=1
        e=data.index(b'\x00',p)
        return data[p:e].decode('utf-8','replace')
    tids=[struct.unpack_from('<I', data, type_ids_off+4*i)[0] for i in range(type_ids_size)]
    out=[]
    for i in range(class_defs_size):
        ci=struct.unpack_from('<I', data, class_defs_off+32*i)[0]
        out.append(s(tids[ci]))
    return out

def jar_classes(jar):
    z=zipfile.ZipFile(jar); res=set()
    for n in z.namelist():
        if n.endswith('.dex'): res|=set(dex_classes(z.read(n)))
    return res

port=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
svc =r"D:\灵动窗口_5200\work\deployed_20261214\services.jar"
opc=jar_classes(port); sc=jar_classes(svc)
print("oplus-services 类=%d  services.jar 类=%d"%(len(opc),len(sc)))
json.dump({"opc":sorted(opc),"svc":sorted(sc)},open(r"D:\灵动窗口_5200\work\cls_index.json","w"))
print("样本:",list(opc)[:3],list(sc)[:3])
print("wm in opc:",sum(1 for c in opc if c.startswith('Lcom/android/server/wm/')),"wm in svc:",sum(1 for c in sc if c.startswith('Lcom/android/server/wm/')))