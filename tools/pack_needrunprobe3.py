# -*- utf-8 -*-
import os, sys, zipfile, hashlib, shutil
MOD = r"D:\灵动窗口_5200\module\flexwin_port"
J = r"D:\灵动窗口_5200\work\out\oplus-services_needrunprobe2_20261212.jar"
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行展开实时画面_20261212.zip"
NAME = sys.argv[1]
Z = os.path.join(r"D:\灵动窗口_5200\out", NAME)
with zipfile.ZipFile(SRC) as pz:
    svc = pz.read("payload/framework/services.jar")
    modnames = [n for n in pz.namelist() if not n.startswith("payload/")]
print("services.jar md5:", hashlib.md5(svc).hexdigest().upper(), len(svc))
print("oplus jar md5:", hashlib.md5(open(J,'rb').read()).hexdigest().upper(), os.path.getsize(J))
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for n in modnames:
        z.write(os.path.join(MOD, n), n)
    z.writestr("payload/framework/services.jar", svc)
    z.write(J, "payload/framework/oplus-services.jar")
d = open(Z,'rb').read()
print("zip", len(d), hashlib.sha256(d).hexdigest().upper())
with zipfile.ZipFile(Z) as z:
    print("testzip:", z.testzip(), "entries:", len(z.namelist()))
shutil.copy2(Z, r"E:\灵动坞OS\安装包")
print("copied", Z)
