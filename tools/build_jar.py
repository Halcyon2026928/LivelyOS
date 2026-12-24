# -*- coding: utf-8 -*-
"""用基线 jar + 打补丁的 classes3.dex + 注入 classes4.dex 重建 oplus-services.jar。"""
import hashlib
import os
import zipfile

BASE = r"D:\灵动窗口_5200\baseline\c17\oplus-services.jar"
OUT = r"D:\灵动窗口_5200\out\oplus-services.jar"
D3 = r"D:\灵动窗口_5200\work\out\classes3.dex"
D4 = r"D:\灵动窗口_5200\work\out\flexwin_classes4.dex"


def main():
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(BASE) as zin, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename == "classes3.dex":
                continue
            if info.filename == "classes4.dex":
                continue
            zout.writestr(info.filename, zin.read(info.filename), compress_type=info.compress_type)
        zout.write(D3, "classes3.dex")
        zout.write(D4, "classes4.dex")
    with zipfile.ZipFile(OUT) as z:
        print("entries:", [(i.filename, i.file_size) for i in z.infolist()])
        print("testzip:", z.testzip())
    print("size:", os.path.getsize(OUT))
    print("md5:", hashlib.md5(open(OUT, "rb").read()).hexdigest().upper())
    print("baseline md5:", hashlib.md5(open(BASE, "rb").read()).hexdigest().upper())


if __name__ == "__main__":
    main()
