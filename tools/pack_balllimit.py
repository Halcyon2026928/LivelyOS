# -*- coding: utf-8 -*-
"""最小化(浮标)上限绑定后台运行配额：getLimitMaxFloatNum 改取 getMaxFlexibleTaskNum，打包。"""
import hashlib
import os
import shutil
import zipfile

BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = r'E:\灵动坞OS\安装包\灵动窗口移植C17_v5.0.0_悬浮球收起高度钉成官方单行_20261213.zip'
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_balllimit_20261213.jar')
NAME = '灵动窗口移植C17_v5.0.0_最小化上限绑定后台运行配额_20261213.zip'
NEW = os.path.join(OUT, NAME)

with open(JAR, 'rb') as f:
    jar_bytes = f.read()
print('jar md5=%s size=%d' % (hashlib.md5(jar_bytes).hexdigest().upper(), len(jar_bytes)))

with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    print('tpl entries=%d' % len(infos))
    with zipfile.ZipFile(NEW, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = jar_bytes if i.filename == 'payload/framework/oplus-services.jar' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            ni.external_attr = i.external_attr
            o.writestr(ni, data)

with zipfile.ZipFile(NEW) as z:
    print('testzip=%s entries=%d' % (z.testzip(), len(z.infolist())))

size = os.path.getsize(NEW)
sha = hashlib.sha256(open(NEW, 'rb').read()).hexdigest()[:8]
print('new=%s size=%d sha256=%s' % (os.path.basename(NEW), size, sha))

for d in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, NAME)
    if not os.path.exists(dst):
        shutil.copy2(NEW, dst)
        print('copied -> %s' % dst)
    else:
        print('exists, skip -> %s' % dst)
