import difflib
a=open(r"D:\灵动窗口_5200\work\backup\WindowStateExtImpl_坞窗输入法门禁放行_20261214.smali",encoding="utf-8",errors="replace").read().split("\n")
b=open(r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\WindowStateExtImpl.smali",encoding="utf-8",errors="replace").read().split("\n")
add=sum(1 for l in difflib.unified_diff(b,a,lineterm="") if l.startswith("+") and not l.startswith("+++"))
dele=sum(1 for l in difflib.unified_diff(b,a,lineterm="") if l.startswith("-") and not l.startswith("---"))
print("相对回撤前: 删除(补丁行)=%d 新增=%d"%(add,dele))