import zipfile
J=r"D:\灵动窗口_5200\work\deployed_20261214\oplus-services.jar"
z=zipfile.ZipFile(J)
for n in z.namelist():
    if n.endswith('.dex'):
        b=z.read(n)
        hit=b"MemBufferBatchRecorder$$ExternalSyntheticLambda0" in b
        hit2=b"Lcom/android/server/onetrace/MemBufferBatchRecorder;" in b
        print(n,len(b),"| Lambda0:",hit,"| MemBufferBatchRecorder:",hit2)