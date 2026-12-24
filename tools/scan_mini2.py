import os
root=r"D:\灵动窗口_5200\work\donor_a16_c3"
for dp,dn,fn in os.walk(root):
    for f in fn:
        if not f.endswith('.smali'): continue
        t=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read()
        for kw in ('MiniWindow','mini_window','TinyWindow','tiny_window','MiniFloat','mini_float'):
            if kw in t: print("%-55s %s x%d"%(f,kw,t.count(kw)))