import zipfile
j=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
z=zipfile.ZipFile(j)
needle=b"LivelyFloatHandleViewManager"
for i in z.infolist():
    if not i.filename.endswith('.dex'): continue
    d=z.read(i.filename)
    c=d.count(needle)
    print("%-16s %10d 次"%(i.filename,c))