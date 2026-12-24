import os, zipfile, hashlib, shutil
MOD=r"D:\灵动窗口_5200\module\flexwin_port"; OUT=r"D:\灵动窗口_5200\out"
J=os.path.join(OUT,"oplus-services_resctx.jar")
Z=os.path.join(OUT,"灵动窗口移植C17_v5.0.0_双jar_自愈_官方资源注入_20261212.zip")
P=os.path.join(OUT,"灵动窗口移植C17_v5.0.0_双jar_自愈_后台运行修复崩溃_20261212.zip")
with zipfile.ZipFile(P) as pz: svc=pz.read("payload/framework/services.jar")
with zipfile.ZipFile(Z,"w",zipfile.ZIP_DEFLATED) as z:
    for n in ["module.prop","post-fs-data.sh","service.sh","action.sh","uninstall.sh","sepolicy.rule"]:
        z.write(os.path.join(MOD,n),n)
    z.writestr("payload/framework/services.jar",svc)
    z.write(J,"payload/framework/oplus-services.jar")
    z.write(os.path.join(MOD,"payload","lively","oplus_lively_res.apk"),"payload/lively/oplus_lively_res.apk")
d=open(Z,"rb").read(); print("zip",len(d),hashlib.sha256(d).hexdigest().upper())
shutil.copy2(Z,r"E:\灵动坞OS\安装包"); print("copied")
