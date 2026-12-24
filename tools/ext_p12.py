import zipfile,os
z=zipfile.ZipFile(r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar")
out=r"D:\灵动窗口_5200\work\port_extra"
for n in ["classes.dex","classes2.dex"]:
    open(os.path.join(out,n),"wb").write(z.read(n)); print(n,"ok",z.getinfo(n).file_size)