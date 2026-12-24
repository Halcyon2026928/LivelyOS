import zipfile, sys

p = r'D:\灵动窗口_5200\module\flexwin_port\payload\framework\oplus-services.jar'
with zipfile.ZipFile(p) as z:
    for i in z.infolist():
        print('%-40s %10d' % (i.filename, i.file_size))
