# -*- coding: utf-8 -*-
import os, zipfile, hashlib

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
OUT = r"D:\灵动窗口_5200\out"
NEW_JAR = os.path.join(OUT, "oplus-services_livelyrun.jar")
ZIP = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行链路_20261212.zip")

# 上一可用版本里的 services.jar 作为参照，确保没有被旧 payload 覆盖
PREV = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_开机探针_20261212.zip")
with zipfile.ZipFile(PREV) as z:
    prev_services = hashlib.sha256(z.read("payload/framework/services.jar")).hexdigest().upper()
    prev_oplus = hashlib.sha256(z.read("payload/framework/oplus-services.jar")).hexdigest().upper()
print("prev services.jar sha256:", prev_services)
print("prev oplus-services.jar sha256:", prev_oplus)

# 本机 services.jar 源
cand = [os.path.join(OUT, "services.jar"), os.path.join(r"D:\灵动窗口_5200", "services.jar")]
src = None
for c in cand:
    if os.path.exists(c):
        src = c
        break
print("services.jar source:", src)
if src:
    with open(src, "rb") as f:
        cur = hashlib.sha256(f.read()).hexdigest().upper()
    print("current services.jar sha256:", cur, "match_prev:", cur == prev_services)

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for name in ["module.prop", "post-fs-data.sh", "service.sh", "action.sh", "uninstall.sh", "sepolicy.rule"]:
        p = os.path.join(MOD, name)
        z.write(p, name)
    with zipfile.ZipFile(PREV) as pz:
        z.writestr("payload/framework/services.jar", pz.read("payload/framework/services.jar"))
    z.write(NEW_JAR, "payload/framework/oplus-services.jar")

with open(ZIP, "rb") as f:
    d = f.read()
print("zip:", os.path.basename(ZIP), len(d), "sha256", hashlib.sha256(d).hexdigest().upper())
with zipfile.ZipFile(ZIP) as z:
    print("testzip:", z.testzip())
    print("oplus in zip:", hashlib.sha256(z.read("payload/framework/oplus-services.jar")).hexdigest().upper())
