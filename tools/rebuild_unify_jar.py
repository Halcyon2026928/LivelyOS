# -*- coding: utf-8 -*-
"""按目标 jar 的条目顺序与时间戳重组 jar（内容用回撤后源码重编的 dex），使哈希可复现。"""
import hashlib
import io
import os
import zipfile

TARGET = r'D:\灵动窗口_5200\work\out\_unify_target.jar'
OUT = r'D:\灵动窗口_5200\work\out\oplus-services_revert_unify_final_20261213.jar'
REPL = {
    'classes3.dex': r'D:\灵动窗口_5200\work\out\classes3_unify_check.dex',
    'classes4.dex': r'D:\灵动窗口_5200\work\out\classes4_revert_check.dex',
}

with zipfile.ZipFile(TARGET) as z:
    infos = z.infolist()
    print('entries:', [(i.filename, i.file_size, i.date_time) for i in infos])
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            if i.filename in REPL:
                data = open(REPL[i.filename], 'rb').read()
            else:
                data = z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = i.compress_type
            ni.external_attr = i.external_attr
            ni.create_system = i.create_system
            ni.internal_attr = i.internal_attr
            ni.flag_bits = i.flag_bits
            o.writestr(ni, data)

data = open(OUT, 'rb').read()
print('out size', len(data), 'md5', hashlib.md5(data).hexdigest().upper())
print('target   ', os.path.getsize(TARGET), hashlib.md5(open(TARGET, 'rb').read()).hexdigest().upper())
