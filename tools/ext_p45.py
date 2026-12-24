import zipfile,os
z=zipfile.ZipFile(r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar")
out=r"D:\灵动窗口_5200\work\port_extra"
os.makedirs(out,exist_ok=True)
for n in ["classes4.dex","classes5.dex"]:
    open(os.path.join(out,n),"wb").write(z.read(n)); print(n,"extracted",len(z.read(n)))