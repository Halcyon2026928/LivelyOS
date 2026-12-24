import os, zipfile, hashlib, shutil

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
OUT = r"D:\灵动窗口_5200\out"
J = r"D:\灵动窗口_5200\work\out\oplus-services_nameicon.jar"
SRC = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行修复崩溃_20261212.zip")
Z = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_卡片名称图标_20261212.zip")

with zipfile.ZipFile(SRC) as pz:
    svc = pz.read("payload/framework/services.jar")
    modnames = [n for n in pz.namelist() if not n.startswith("payload/")]

with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for n in modnames:
        z.write(os.path.join(MOD, n), n)
    z.writestr("payload/framework/services.jar", svc)
    z.write(J, "payload/framework/oplus-services.jar")

d = open(Z, "rb").read()
print("zip", len(d), hashlib.sha256(d).hexdigest().upper())
print("mod entries", modnames)
dst = r"E:\灵动坞OS\安装包"
shutil.copy2(Z, dst)
print("copied to", dst)

