import zipfile
z=zipfile.ZipFile(r"D:\灵动窗口_5200\work\out\oplus-services_backhide_20261214.jar")
for n in z.namelist():
    d=z.read(n)
    if n.endswith(".dex"):
        print(n, len(d), "LivelyFHVManager" if b"LivelyFloatHandleViewManager" in d else "-", "QuickBackInputPolicy" if b"QuickBackInputPolicy" in d else "-")
    else:
        print(n, len(d))
