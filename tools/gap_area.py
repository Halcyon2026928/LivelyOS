# -*- coding: utf-8 -*-
import os,re,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORTS=[r"D:\灵动窗口_5200\work\c3_dep_20261214",r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5"]
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def norm_m(l):
    s=re.sub(r'^(public|private|protected|static|final|synthetic|abstract|declared-synchronized|constructor|varargs|native|bridge|volatile|transient|\s)+','',l.strip())
    return s.replace(' ','')
def scan(roots):
    data={}
    for root in roots:
        for dp,_,fs in os.walk(root):
            for f in fs:
                if not f.endswith('.smali'):continue
                cls=None;ms=[];cur=None;b=0;bs={}
                for ln in open(os.path.join(dp,f),encoding='utf-8',errors='replace'):
                    st=ln.strip()
                    if cls is None:
                        m=CLS.match(st)
                        if m: cls=m.group(1)
                        continue
                    if st.startswith('.method'): cur=norm_m(st[7:]);ms.append(cur);b=0;continue
                    if cur is not None:
                        if st=='.end method': bs[cur]=b;cur=None;continue
                        if st=='' or st[0]=='.': continue
                        b+=1
                if cls and cls not in data: data[cls]={'f':os.path.join(dp,f),'m':ms,'b':bs}
    return data
d=scan([DONOR]);p=scan(PORTS)
SYN=re.compile(r'\$\$ExternalSyntheticLambda|\$r8\$lambda\$|-\$\$Nest\$|^lambda\$|^access\$')
def rel(c,rx): return re.search(rx,c.split('/')[-1]) is not None
for title,rx in [('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),('旋转',r'(Orientation|Rotation|SquareDisplay|CompactWindow)')]:
    print("="*20,title,"="*20)
    for k in sorted([x for x in d if rel(x,rx)]):
        if k not in p: print("[整类缺失]",k); continue
        dm={m for m in d[k]['m'] if not SYN.search(m)}; pm={m for m in p[k]['m'] if not SYN.search(m)}
        miss=sorted(dm-pm)
        stubs=[(m,d[k]['b'][m],p[k]['b'][m]) for m in (dm&pm) if d[k]['b'][m]>=25 and p[k]['b'].get(m,99)<=8]
        if miss or stubs:
            print("*",k," 缺方法%d 空壳%d"%(len(miss),len(stubs)))
            for m in miss: print("     -",m)
            for m,db,pb in stubs: print("     ~",m,"(官方%d/移植%d)"%(db,pb))