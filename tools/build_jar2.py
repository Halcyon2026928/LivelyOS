# -*- utf-8 -*-
"""通用 jar 重建：保留基线条目，只替换/追加指定 dex。
用法: python build_jar2.py <baseline.jar> <out.jar> <entry=dexpath> ..."""
import hashlib
import os
import sys
import zipfile


def main():
    base, out = sys.argv[1], sys.argv[2]
    repl = {}
    for spec in sys.argv[3:]:
        name, path = spec.split("=", 1)
        repl[name] = path

    if os.path.exists(out):
        os.remove(out)
    with zipfile.ZipFile(base) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename in repl:
                continue
            zout.writestr(info.filename, zin.read(info.filename), compress_type=info.compress_type)
        for name, path in repl.items():
            zout.write(path, name)

    with zipfile.ZipFile(out) as z:
        print("entries:", [(i.filename, i.file_size) for i in z.infolist() if i.filename.endswith(".dex")])
        print("testzip:", z.testzip())
    print("out size:", os.path.getsize(out))
    print("out md5:", hashlib.md5(open(out, "rb").read()).hexdigest().upper())
    print("base md5:", hashlib.md5(open(base, "rb").read()).hexdigest().upper())


if __name__ == "__main__":
    main()
