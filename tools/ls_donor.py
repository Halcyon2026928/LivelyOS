import zipfile
for p in [r"E:\工作\gt8p\framework5200\system\system\framework\oplus-services.jar"]:
    z=zipfile.ZipFile(p)
    print(p)
    for i in z.infolist(): print("   %-20s %d"%(i.filename,i.file_size))