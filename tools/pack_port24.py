# -*- coding: utf-8 -*-
"""把补齐方法后的 jar 替换进模板 zip。"""
import hashlib
import os
import shutil
import zipfile

BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = os.path.join(OUT, '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_20261212.zip')
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_port24_20261212.jar')
NEW = os.path.join(OUT, '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_卡片画面探针_补齐24方法_20261212.zip')

jar_bytes = open(JAR, 'rb').read()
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
print('new=%s size=%d sha256=%s' % (os.path.basename(NEW), os.path.getsize(NEW),
                                    hashlib.sha256(open(NEW, 'rb').read()).hexdigest()[:8]))

for dst in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(dst, exist_ok=True)
    p = os.path.join(dst, os.path.basename(NEW))
    if os.path.exists(p):
        print('SKIP exists:', p)
    else:
        shutil.copy2(NEW, p)
        print('copied ->', p)
