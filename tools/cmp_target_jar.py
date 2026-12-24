import zipfile, hashlib
z=r"D:\灵动窗口_5200\out\灵动窗口移植C17_v5.0.0_双jar_自愈_实时画面2006透传_20261212.zip"
with zipfile.ZipFile(z) as p:
    d=p.read("payload/framework/oplus-services.jar")
print("target jar", len(d), hashlib.md5(d).hexdigest().upper())
