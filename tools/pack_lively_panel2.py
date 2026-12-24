# -*- coding: utf-8 -*-
import os, zipfile, hashlib, shutil

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
OUT = r"D:\灵动窗口_5200\out"
NEW_JAR = os.path.join(OUT, "oplus-services_livelypanel2.jar")
ZIP = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_灵动窗口面板_修复开机卡顿_20261212.zip")
PREV = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行修复崩溃_20261212.zip")
DROP = r"E:\灵动坞OS\安装包"

with zipfile.ZipFile(PREV) as pz:
    services = pz.read("payload/framework/services.jar")
print("services.jar sha256:", hashlib.sha256(services).hexdigest().upper())

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for name in ["module.prop", "post-fs-data.sh", "service.sh", "action.sh", "uninstall.sh", "sepolicy.rule"]:
        z.write(os.path.join(MOD, name), name)
    z.writestr("payload/framework/services.jar", services)
    z.write(NEW_JAR, "payload/framework/oplus-services.jar")

with open(ZIP, "rb") as f:
    d = f.read()
print("zip:", os.path.basename(ZIP), len(d), hashlib.sha256(d).hexdigest().upper())
with zipfile.ZipFile(ZIP) as z:
    print("testzip:", z.testzip())
    print("oplus:", hashlib.sha256(z.read("payload/framework/oplus-services.jar")).hexdigest().upper())

if os.path.isdir(DROP):
    shutil.copy2(ZIP, DROP)
    print("copied ->", DROP)
