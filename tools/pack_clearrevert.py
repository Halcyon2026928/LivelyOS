# -*- coding: utf-8 -*-
"""清除：保留官方 dispatchLivelyStateChangeForRemoveAll，回撤 resetToFull 改动，打包。"""
import hashlib
import os
import shutil
import zipfile

BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = os.path.join(
    OUT,
    '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_卡片画面探针_补齐24方法_清task空crop_20261212.zip',
)
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_clearrevert_20261212.jar')
NAME = '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_卡片画面探针_补齐24方法_修正minimize需要运行分支_恢复小窗补lively收尾_补齐copy字段_撤回resetToFull_20261212.zip'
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
