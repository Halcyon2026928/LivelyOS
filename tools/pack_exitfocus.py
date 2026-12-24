# -*- coding: utf-8 -*-
import zipfile, os, hashlib

DEPLOY = r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
NEWDEX = r"D:\灵动窗口_5200\work\out\classes3_exitfocus_20261214.dex"
OUTJAR = r"D:\灵动窗口_5200\work\out\oplus-services_exitfocus_20261214.jar"
ZTPL   = r"E:\灵动坞OS\安装包\灵动窗口RMX5200_5_0_5.zip"
OUTZIP = r"E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_退出移交焦点_20261214.zip"

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

print("dex %d %s" % (os.path.getsize(NEWDEX), md5(NEWDEX)))

zin = zipfile.ZipFile(DEPLOY); zout = zipfile.ZipFile(OUTJAR, 'w')
for it in zin.infolist():
    d = zin.read(it.filename)
    if it.filename == 'classes3.dex':
        d = open(NEWDEX, 'rb').read()
    zi = zipfile.ZipInfo(it.filename, it.date_time)
    zi.compress_type = it.compress_type
    zi.external_attr = it.external_attr
    zout.writestr(zi, d)
zout.close(); zin.close()
print("jar %d %s" % (os.path.getsize(OUTJAR), md5(OUTJAR)))

zt = zipfile.ZipFile(ZTPL); zo = zipfile.ZipFile(OUTZIP, 'w', zipfile.ZIP_DEFLATED)
for it in zt.infolist():
    d = zt.read(it.filename)
    if it.filename == 'payload/framework/oplus-services.jar':
        d = open(OUTJAR, 'rb').read()
    zi = zipfile.ZipInfo(it.filename, it.date_time)
    zi.compress_type = it.compress_type
    zi.external_attr = it.external_attr
    zo.writestr(zi, d)
zo.close(); zt.close()
print("zip %d %s" % (os.path.getsize(OUTZIP), md5(OUTZIP)))

z = zipfile.ZipFile(OUTZIP)
print("payload services.jar sha256:", hashlib.sha256(z.read("payload/framework/services.jar")).hexdigest())
print("payload oplus-services.jar md5:", hashlib.md5(z.read("payload/framework/oplus-services.jar")).hexdigest())
print("payload module.prop:", z.read("module.prop").decode("utf-8", "replace").replace("\n", " | "))