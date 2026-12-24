import hashlib, os, shutil, zipfile
TPL=r"E:\灵动坞OS\安装包\灵动窗口RMX5200_5_0_5.zip"
JAR=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
NAME="灵动窗口RMX5200_v5.0.5_回撤坞窗输入法门禁放行_20261214.zip"
OUT=os.path.join(r"D:\灵动窗口_5200\out", NAME)
STAGE=os.path.join(r"D:\灵动窗口_5200\out","push_revert_tmp.zip")
jb=open(JAR,"rb").read()
print("jar md5=%s size=%d"%(hashlib.md5(jb).hexdigest().upper(),len(jb)))
with zipfile.ZipFile(TPL) as z:
    infos=z.infolist()
    print("template entries:",[(i.filename,i.file_size) for i in infos])
    with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data=jb if i.filename=="payload/framework/oplus-services.jar" else z.read(i.filename)
            ni=zipfile.ZipInfo(i.filename,i.date_time); ni.compress_type=zipfile.ZIP_DEFLATED
            ni.external_attr=i.external_attr; o.writestr(ni,data)
with zipfile.ZipFile(OUT) as z:
    print("testzip",z.testzip(),"entries",len(z.infolist()))
    for i in z.infolist():
        h=hashlib.md5(z.read(i.filename)).hexdigest().upper()
        print("  %-45s %8d %s"%(i.filename,i.file_size,h))
b=open(OUT,"rb").read()
print("pkg size=%d md5=%s"%(len(b),hashlib.md5(b).hexdigest().upper()))
for d in (r"E:\灵动坞OS\安装包", r"E:\灵动坞OS\版本备份\5200模块"):
    os.makedirs(d,exist_ok=True)
    dst=os.path.join(d,NAME)
    shutil.copy2(OUT,dst); print("copied ->",dst)
shutil.copy2(OUT,STAGE); print("staged")