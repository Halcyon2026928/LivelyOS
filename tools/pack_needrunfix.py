# -*- coding: utf-8 -*-
import zipfile, shutil, os, hashlib
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_needRun探针_20261212.zip"
DST = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_needRun嵌套修正_20261212.zip"
J   = r"D:\灵动窗口_5200\work\out\oplus-services_needrunfix_20261212.jar"
REPL = "payload/framework/oplus-services.jar"
zin = zipfile.ZipFile(SRC)
zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename == REPL:
        data = open(J, "rb").read()
    zout.writestr(item, data)
zout.close()
print("entries", len(zipfile.ZipFile(DST).namelist()), os.path.getsize(DST),
      hashlib.sha256(open(DST,'rb').read()).hexdigest()[:16])
print("testzip", zipfile.ZipFile(DST).testzip())
dst2 = r"E:\灵动坞OS\安装包\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_needRun嵌套修正_20261212.zip"
shutil.copy2(DST, dst2)
print("copied", os.path.getsize(dst2))
