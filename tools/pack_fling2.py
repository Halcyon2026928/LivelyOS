# -*- coding: utf-8 -*-
import zipfile, shutil, os, hashlib
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_20261212.zip"
NAME = "灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_寄存器修正_20261212.zip"
DST = os.path.join(r"D:\灵动窗口_5200\out", NAME)
J = r"D:\灵动窗口_5200\work\out\oplus-services_fling2_20261212.jar"
REPL = "payload/framework/oplus-services.jar"
zin = zipfile.ZipFile(SRC)
zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    zout.writestr(it, open(J, 'rb').read() if it.filename == REPL else zin.read(it.filename))
zout.close()
print("entries", len(zipfile.ZipFile(DST).namelist()), os.path.getsize(DST),
      hashlib.sha256(open(DST, 'rb').read()).hexdigest()[:16], zipfile.ZipFile(DST).testzip())
for d in (r"E:\灵动坞OS\安装包", r"E:\灵动坞OS\版本备份\5200模块"):
    os.makedirs(d, exist_ok=True)
    shutil.copy2(DST, os.path.join(d, NAME))
print("copied + archived")
