# -*- coding: utf-8 -*-
import zipfile,os,hashlib,shutil
DEPLOY=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
NEWDEX=r"D:\灵动窗口_5200\work\out\classes3_splice_20261214.dex"
OUTJAR=r"D:\灵动窗口_5200\work\out\oplus-services_splice_20261214.jar"
TPL=r"E:\灵动坞OS\安装包\灵动窗口RMX5200_5_0_5.zip"
OUTZIP=r"E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_补全官方灵动窗口缺口_20261214.zip"
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest().upper()
# 1) 替换 classes3.dex
zin=zipfile.ZipFile(DEPLOY)
zout=zipfile.ZipFile(OUTJAR,'w')
for it in zin.infolist():
    data=zin.read(it.filename)
    if it.filename=='classes3.dex':
        data=open(NEWDEX,'rb').read()
    zi=zipfile.ZipInfo(it.filename,it.date_time)
    zi.compress_type=it.compress_type
    zi.external_attr=it.external_attr
    zout.writestr(zi,data)
zout.close(); zin.close()
print("jar:",OUTJAR,os.path.getsize(OUTJAR),md5(OUTJAR))
# 2) 组模块包
zt=zipfile.ZipFile(TPL)
zo=zipfile.ZipFile(OUTZIP,'w',zipfile.ZIP_DEFLATED)
for it in zt.infolist():
    data=zt.read(it.filename)
    if it.filename=='payload/framework/oplus-services.jar':
        data=open(OUTJAR,'rb').read()
    zi=zipfile.ZipInfo(it.filename,it.date_time)
    zi.compress_type=it.compress_type
    zi.external_attr=it.external_attr
    zo.writestr(zi,data)
zo.close(); zt.close()
print("zip:",OUTZIP,os.path.getsize(OUTZIP),md5(OUTZIP))
z=zipfile.ZipFile(OUTZIP)
for i in z.infolist(): print("  ",i.filename,i.file_size)
import re
print(z.read('module.prop').decode())