# -*- coding: utf-8 -*-
import zipfile, shutil, os, hashlib
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_needRun探针_20261212.zip"
NAME = "灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_needRun嵌套+lambda修_20261212.zip"
DST = os.path.join(r"D:\灵动窗口_5200\out", NAME)
J   = r"D:\灵动窗口_5200\work\out\oplus-services_livelyfix_20261212.jar"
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
      hashlib.sha256(open(DST,'rb').read()).hexdigest()[:16], "testzip", zipfile.ZipFile(DST).testzip())
shutil.copy2(DST, os.path.join(r"E:\灵动坞OS\安装包", NAME))
print("copied ok")
