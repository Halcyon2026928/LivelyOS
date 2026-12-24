import zipfile,os
z=zipfile.ZipFile(r"E:\工作\gt8p\framework5200\system\system\framework\oplus-services.jar")
out=r"D:\灵动窗口_5200\work\donor_a16_dex"
os.makedirs(out,exist_ok=True)
for n in ["classes.dex","classes2.dex","classes3.dex"]:
    open(os.path.join(out,n),"wb").write(z.read(n))
    print(n,"ok")