# -*- coding: utf-8 -*-
"""收球后容器 alpha 兜底修复：重组 jar 并打 KSU zip（新文件名，不覆盖旧包）。"""
import hashlib
import os
import shutil
import zipfile

BASE = r'D:\灵动窗口_5200'
SRC_JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_official3fix_20261213.jar')
NEW_JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_ballalpha_fix2_20261213.jar')
DEX3 = os.path.join(BASE, 'work', 'out', 'classes3_ballalpha_fix2_20261213.dex')
TPL = r'E:\灵动坞OS\安装包\灵动窗口移植C17_v5.0.0_官方三件套上限12修复访问器_20261213.zip'
NAME = '灵动窗口移植C17_v5.0.0_收球容器alpha兜底修复校验_20261213.zip'
OUTZIP = os.path.join(BASE, 'out', NAME)

# 1) 用源 jar 的条目顺序/时间戳重组，仅替换 classes3.dex
with zipfile.ZipFile(SRC_JAR) as z:
    infos = z.infolist()
    with zipfile.ZipFile(NEW_JAR, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = open(DEX3, 'rb').read() if i.filename == 'classes3.dex' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = i.compress_type
            ni.external_attr = i.external_attr
            ni.create_system = i.create_system
            ni.internal_attr = i.internal_attr
            ni.flag_bits = i.flag_bits
            o.writestr(ni, data)

jar_bytes = open(NEW_JAR, 'rb').read()
print('jar md5=%s size=%d' % (hashlib.md5(jar_bytes).hexdigest().upper(), len(jar_bytes)))
with zipfile.ZipFile(NEW_JAR) as z:
    for n in ('classes.dex', 'classes2.dex', 'classes3.dex', 'classes4.dex', 'classes5.dex'):
        try:
            print('  %s md5=%s' % (n, hashlib.md5(z.read(n)).hexdigest().upper()))
        except KeyError:
            pass

# 2) 打 KSU zip，模板取当前机上生效包
with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    with zipfile.ZipFile(OUTZIP, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = jar_bytes if i.filename == 'payload/framework/oplus-services.jar' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            ni.external_attr = i.external_attr
            o.writestr(ni, data)

with zipfile.ZipFile(OUTZIP) as z:
    print('testzip=%s entries=%d' % (z.testzip(), len(z.infolist())))
    print('jar in zip md5=%s' % hashlib.md5(z.read('payload/framework/oplus-services.jar')).hexdigest().upper())
    sj = hashlib.md5(z.read('payload/framework/services.jar')).hexdigest().upper()
    print('services.jar md5=%s' % sj)
    assert sj == 'A53D05E5AEB1267CC9DA77177746BA90', 'services.jar 被覆盖！'

size = os.path.getsize(OUTZIP)
sha = hashlib.sha256(open(OUTZIP, 'rb').read()).hexdigest()[:8]
print('new=%s size=%d sha256=%s' % (NAME, size, sha))

for d in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, NAME)
    if not os.path.exists(dst):
        shutil.copy2(OUTZIP, dst)
        print('copied -> %s' % dst)
    else:
        print('exists, skip -> %s' % dst)
