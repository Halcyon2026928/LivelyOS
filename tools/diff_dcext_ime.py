import re,os
def methods(p):
    txt=open(p,encoding="utf-8",errors="replace").read().split("\n")
    out={};cur=None;buf=[]
    for ln in txt:
        m=re.match(r"^\.method\s+(.*)$",ln)
        if m: cur=m.group(1).strip();buf=[ln];continue
        if cur is not None:
            buf.append(ln)
            if ln.strip()==".end method": out[cur]="\n".join(buf);cur=None;buf=[]
    return out
A=r"D:\灵动窗口_5200\work\official5200_c3\smali\com\android\server\wm\DisplayContentExtImpl.smali"
B=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\DisplayContentExtImpl.smali"
ma,mb=methods(A),methods(B)
keys=[k for k in mb if re.search(r'Ime|PocketStudio',k)]
for k in sorted(keys):
    st = "SAME" if k in ma and ma[k]==mb[k] else ("DIFF" if k in ma else "ADDED")
    print(st,"|",k, "| base_lines=%d ours_lines=%d"%(len(ma.get(k,"").split("\n")),len(mb[k].split("\n"))))
