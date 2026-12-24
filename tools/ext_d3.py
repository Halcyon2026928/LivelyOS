import zipfile
z=zipfile.ZipFile(r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar")
open(r"D:\灵动窗口_5200\work\tmp_d3\classes3.dex","wb").write(z.read("classes3.dex"))
print("ok")