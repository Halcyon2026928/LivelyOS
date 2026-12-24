import hashlib, os, zipfile
DEP=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
D3=r"D:\灵动窗口_5200\work\out\classes3_revert_20261214.dex"
OUT=r"D:\灵动窗口_5200\work\out\oplus-services_revert_20261214.jar"
if os.path.exists(OUT): os.remove(OUT)
d3=open(D3,"rb").read()
with zipfile.ZipFile(DEP) as zin, zipfile.ZipFile(OUT,"w") as zo:
    for i in zin.infolist():
        data = d3 if i.filename=="classes3.dex" else zin.read(i.filename)
        ni=zipfile.ZipInfo(i.filename, i.date_time)
        ni.compress_type=i.compress_type
        ni.external_attr=i.external_attr
        ni.internal_attr=i.internal_attr
        ni.create_system=i.create_system
        zo.writestr(ni,data)
b=open(OUT,"rb").read()
print("out size=%d md5=%s"%(len(b),hashlib.md5(b).hexdigest().upper()))
print("baseline  =2829B764534DD10B75674FDD4E1C6A3B")
with zipfile.ZipFile(OUT) as z:
    print("testzip",z.testzip())
    for i in z.infolist(): print("  ",i.filename,i.file_size,i.compress_type)