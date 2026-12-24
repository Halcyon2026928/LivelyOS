# -*- coding: utf-8 -*-
import zipfile, os, hashlib

DEPLOY = r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
D3 = r"D:\灵动窗口_5200\work\out\classes3_backgate_20261215.dex"
D4 = r"D:\灵动窗口_5200\work\out\classes4_lively1fps_20261215.dex"
OUTJAR = r"D:\灵动窗口_5200\work\out\oplus-services_backgate_20261215.jar"
ZTPL = r"E:\灵动坞OS\安装包\灵动窗口RMX5200_5_0_5.zip"
OUTZIP = r"E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_返回不吃卡片_20261215.zip"


def md5b(b):
    return hashlib.md5(b).hexdigest()


print("dex3", os.path.getsize(D3), md5b(open(D3, 'rb').read()))
print("dex4", os.path.getsize(D4), md5b(open(D4, 'rb').read()))

zin = zipfile.ZipFile(DEPLOY)
zout = zipfile.ZipFile(OUTJAR, 'w')
for it in zin.infolist():
    d = zin.read(it.filename)
    if it.filename == 'classes3.dex':
        d = open(D3, 'rb').read()
    elif it.filename == 'classes4.dex':
        d = open(D4, 'rb').read()
    zi = zipfile.ZipInfo(it.filename, it.date_time)
    zi.compress_type = it.compress_type
    zi.external_attr = it.external_attr
    zout.writestr(zi, d)
zout.close(); zin.close()
jb = open(OUTJAR, 'rb').read()
print("jar", len(jb), md5b(jb))

zt = zipfile.ZipFile(ZTPL)
zo = zipfile.ZipFile(OUTZIP, 'w', zipfile.ZIP_DEFLATED)
for it in zt.infolist():
    d = zt.read(it.filename)
    if it.filename == 'payload/framework/oplus-services.jar':
        d = jb
    zi = zipfile.ZipInfo(it.filename, it.date_time)
    zi.compress_type = it.compress_type
    zi.external_attr = it.external_attr
    zo.writestr(zi, d)
zo.close(); zt.close()
zb = open(OUTZIP, 'rb').read()
print("zip", len(zb), md5b(zb))

z = zipfile.ZipFile(OUTZIP)
print("payload services.jar sha256:", hashlib.sha256(z.read("payload/framework/services.jar")).hexdigest())
j = zipfile.ZipFile(OUTJAR)
print("jar c3:", md5b(j.read("classes3.dex")))
print("jar c4:", md5b(j.read("classes4.dex")))