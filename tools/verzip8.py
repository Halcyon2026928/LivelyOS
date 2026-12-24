import zipfile,hashlib
z=zipfile.ZipFile(r"E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_旋转收球保持屏外_20261214.zip")
print("模块条目:")
for i in z.infolist(): print("  %-52s %10d"%(i.filename,i.file_size))
h=hashlib.sha256(z.read("payload/framework/services.jar")).hexdigest()
print("payload/framework/services.jar sha256:",h)
print("与上一可用版本一致:","b9568b41620f7fdb4013098b2de49d3eeea5923ed4ba04f557a1c8cfc043de83"==h)
h2=hashlib.md5(z.read("payload/framework/oplus-services.jar")).hexdigest()
print("payload/framework/oplus-services.jar md5:",h2)