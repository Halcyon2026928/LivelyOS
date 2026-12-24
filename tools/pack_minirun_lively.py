# -*- utf-8 -*-
"""打包：后台运行收球后展开 lively 实时画面面板（最小化保持原收球）。
以 4:39 的“指令级一致”包为模板，仅替换 payload/framework/oplus-services.jar。"""
import os, sys, zipfile, hashlib, shutil

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
J = r"D:\灵动窗口_5200\work\out\oplus-services_minirunlively_20261212.jar"
SRC = r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_回撤到实时画面2006透传_指令级一致_20261212.zip"
NAME = sys.argv[1]
Z = os.path.join(r"D:\灵动窗口_5200\out", NAME)

with zipfile.ZipFile(SRC) as pz:
    svc = pz.read("payload/framework/services.jar")
    old_op = pz.read("payload/framework/oplus-services.jar")
    modnames = [n for n in pz.namelist() if not n.startswith("payload/")]

print("模板 services.jar md5:", hashlib.md5(svc).hexdigest().upper(), len(svc))
print("模板 oplus-services.jar md5:", hashlib.md5(old_op).hexdigest().upper(), len(old_op))
print("新 oplus-services.jar md5:", hashlib.md5(open(J, "rb").read()).hexdigest().upper(), os.path.getsize(J))

with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for n in modnames:
        z.write(os.path.join(MOD, n), n)
    z.writestr("payload/framework/services.jar", svc)
    z.write(J, "payload/framework/oplus-services.jar")

d = open(Z, "rb").read()
print("zip", len(d), hashlib.sha256(d).hexdigest().upper())
with zipfile.ZipFile(Z) as z:
    print("testzip:", z.testzip())
    print("entries:", len(z.namelist()))
shutil.copy2(Z, r"E:\灵动坞OS\安装包")
print("copied", Z)
