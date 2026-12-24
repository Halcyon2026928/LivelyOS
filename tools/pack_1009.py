# -*- utf-8 -*-
import os, sys, zipfile, hashlib, shutil

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
J = r"D:\灵动窗口_5200\work\out\oplus-services_lively7.jar"
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_回撤2006透传重新打包_20261212.zip"
NAME = sys.argv[1]
Z = os.path.join(r"D:\灵动窗口_5200\out", NAME)

with zipfile.ZipFile(SRC) as pz:
    svc = pz.read("payload/framework/services.jar")
    modnames = [n for n in pz.namelist() if not n.startswith("payload/")]

with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for n in modnames:
        z.write(os.path.join(MOD, n), n)
    z.writestr("payload/framework/services.jar", svc)
    z.write(J, "payload/framework/oplus-services.jar")

d = open(Z, "rb").read()
print("jar", os.path.getsize(J), hashlib.md5(open(J, "rb").read()).hexdigest().upper())
print("zip", len(d), hashlib.sha256(d).hexdigest().upper())
shutil.copy2(Z, r"E:\灵动坞OS\安装包")
print("copied", Z)
