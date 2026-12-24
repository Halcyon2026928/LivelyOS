# -*- coding: utf-8 -*-
"""打包「官方三件套上限12」版本（新文件名，不覆盖旧包）。"""
import hashlib
import os
import shutil
import zipfile

BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = r'E:\灵动坞OS\安装包\灵动窗口移植C17_v5.0.0_后台运行走官方统一出口_20261213.zip'
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_official3fix_20261213.jar')
NAME = '灵动窗口移植C17_v5.0.0_官方三件套上限12修复访问器_20261213.zip'
NEW = os.path.join(OUT, NAME)

with open(JAR, 'rb') as f:
    jar_bytes = f.read()
print('jar md5=%s size=%d' % (hashlib.md5(jar_bytes).hexdigest().upper(), len(jar_bytes)))

with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    with zipfile.ZipFile(NEW, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = jar_bytes if i.filename == 'payload/framework/oplus-services.jar' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            ni.external_attr = i.external_attr
            o.writestr(ni, data)

with zipfile.ZipFile(NEW) as z:
    print('testzip=%s entries=%d' % (z.testzip(), len(z.infolist())))
    jb = z.read('payload/framework/oplus-services.jar')
    print('jar in zip md5=%s' % hashlib.md5(jb).hexdigest().upper())
    print('services.jar md5=%s' % hashlib.md5(z.read('payload/framework/services.jar')).hexdigest().upper())

size = os.path.getsize(NEW)
sha = hashlib.sha256(open(NEW, 'rb').read()).hexdigest()[:8]
print('new=%s size=%d sha256=%s' % (NAME, size, sha))

for d in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, NAME)
    if not os.path.exists(dst):
        shutil.copy2(NEW, dst)
        print('copied -> %s' % dst)
    else:
        print('exists, skip -> %s' % dst)
