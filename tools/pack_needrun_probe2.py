import os, zipfile, hashlib, shutil

MOD = r"D:\灵动窗口_5200\module\flexwin_port"
OUT = r"D:\灵动窗口_5200\out"
J = r"D:\灵动窗口_5200\work\out\oplus-services_lively7.jar"
SRC = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_回撤2006透传重新打包_20261212.zip")
Z = os.path.join(OUT, "灵动窗口移植C17_v5.0.0_双jar_自愈_实时画面needRun探针安全版_20261212.zip")

with zipfile.ZipFile(SRC) as pz:
    svc = pz.read("payload/framework/services.jar")
    modnames = [n for n in pz.namelist() if not n.startswith("payload/")]

with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for n in modnames:
        z.write(os.path.join(MOD, n), n)
    z.writestr("payload/framework/services.jar", svc)
    z.write(J, "payload/framework/oplus-services.jar")

d = open(Z, "rb").read()
print("jar", os.path.getsize(J))
print("zip", len(d), hashlib.sha256(d).hexdigest().upper())
shutil.copy2(Z, r"E:\灵动坞OS\安装包")
print("copied")
