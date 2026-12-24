import hashlib, os, shutil, zipfile
BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = r'E:\灵动坞OS\安装包\灵动窗口移植C17_v5.0.0_卡片裁剪底兼顾清除按钮与容器底_20261213.zip'
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_clearbottom_rebuild_20261213.jar')
NAME = '灵动窗口移植C17_v5.0.0_回撤到裁剪底兼顾清除与容器底_20261213.zip'
NEW = os.path.join(OUT, NAME)
STAGE = os.path.join(OUT, 'push_tmp.zip')
jb = open(JAR, 'rb').read()
print('jar md5=%s size=%d' % (hashlib.md5(jb).hexdigest().upper(), len(jb)))
with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    with zipfile.ZipFile(NEW, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = jb if i.filename == 'payload/framework/oplus-services.jar' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            ni.external_attr = i.external_attr
            o.writestr(ni, data)
with zipfile.ZipFile(NEW) as z:
    print('testzip=%s entries=%d' % (z.testzip(), len(z.infolist())))
blob = open(NEW, 'rb').read()
print('size=%d sha256=%s' % (len(blob), hashlib.sha256(blob).hexdigest()[:8]))
for d in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, NAME)
    if not os.path.exists(dst):
        shutil.copy2(NEW, dst); print('copied ->', dst)
    else:
        print('exists, skip ->', dst)
shutil.copy2(NEW, STAGE)
print('staged')
