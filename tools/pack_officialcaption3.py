import hashlib, os, shutil, zipfile
BASE = r'D:\灵动窗口_5200'
OUT = os.path.join(BASE, 'out')
TPL = os.path.join(OUT, '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_卡片画面探针_补齐24方法_清task空crop_20261212.zip')
JAR = os.path.join(BASE, 'work', 'out', 'oplus-services_officialcaption3_20261213.jar')
NAME = '灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行实时画面_最小化自由小窗_卡片点击修复_点球fling缩球官方分支_球随坞窗显隐_寄存器修正_卡片画面探针_补齐24方法_修正minimize需要运行分支_恢复小窗补lively收尾_补齐copy字段_清除按官方退出任务_球显隐对齐缓存_点球即收球_含fling入口_入口探针寄存器修正_坞窗显示强制隐藏球_后台运行先收标题栏_点球门限对齐官方_去探针_照搬官方标题栏浮层_补A17继承链方法_补游离后台运行按钮_20261213.zip'
TMP = os.path.join(OUT, '_build_tmp3.zip')
jb = open(JAR, 'rb').read()
print('jar md5=%s size=%d' % (hashlib.md5(jb).hexdigest().upper(), len(jb)))
with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    with zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED) as o:
        for i in infos:
            data = jb if i.filename == 'payload/framework/oplus-services.jar' else z.read(i.filename)
            ni = zipfile.ZipInfo(i.filename, i.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            ni.external_attr = i.external_attr
            o.writestr(ni, data)
with zipfile.ZipFile(TMP) as z:
    print('testzip=%s entries=%d' % (z.testzip(), len(z.infolist())))
src = open(TMP, 'rb').read()
print('size=%d sha256=%s' % (len(src), hashlib.sha256(src).hexdigest()[:8]))


def write_long(path, data):
    with open('\\\\?\\' + path, 'wb') as f:
        f.write(data)


for d in (r'E:\灵动坞OS\安装包', r'E:\灵动坞OS\版本备份\5200模块'):
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, NAME)
    if not os.path.exists('\\\\?\\' + dst):
        write_long(dst, src)
        print('copied ->', dst)
    else:
        print('exists, skip ->', dst)
os.remove(TMP)
