import zipfile,hashlib
j=r"D:\灵动窗口_5200\work\out\oplus-services_splice8_20261214.jar"
z=zipfile.ZipFile(j)
h=hashlib.sha256(z.read("services.jar")).hexdigest()
print("新jar内 services.jar sha256:",h)
print("是否与上一版一致:",h.startswith("b9568b41620f7fdb4013098b2de49d3eeea5923ed4ba04f557a1c8cfc043de83"))
print("条目数:",len(z.infolist()),"classes3.dex:",z.getinfo("classes3.dex").file_size)