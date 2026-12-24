# -*- coding: utf-8 -*-
import os,re,sys,json,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3   =r"D:\灵动窗口_5200\work\c3_dep_20261214"
OTHER=[r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
BACKUP=r"D:\灵动窗口_5200\work\backup\splice_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
def idx(root):
    d={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f); cls=None
            with open(p,encoding='utf-8',errors='replace') as fh:
                for ln in fh:
                    s=ln.strip()
                    if cls is None:
                        m=CLS.match(s)
                        if m: cls=m.group(1)
                        continue
                    if s.startswith('.method') or s.startswith('.field'): break
            if cls and cls not in d: d[cls]=p
    return d
def mkey(line):
    s=line.strip()[7:].strip() if line.strip().startswith('.method') else line.strip()
    i=s.find('(')
    if i<0: return s
    return s[s.rfind(' ',0,i)+1:].replace(' ','')
def parse(path):
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    methods={};fields={};i=0;cur=None;buf=[]
    while i<len(L):
        s=L[i].strip()
        if cur is not None:
            buf.append(L[i])
            if s=='.end method':
                k=mkey(buf[0]); methods[k]='\n'.join(buf); cur=None; buf=[]
        elif s.startswith('.method'):
            cur=s; buf=[L[i]]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]
            typ=s.split(':',1)[1].split('=')[0].strip() if ':' in s else ''
            fields[nm+':'+typ]=s
        i+=1
    return methods,fields
def type_refs(txt):
    return set(re.findall(r'Lcom/android/server/wm/[\w/$]+;',txt)) | set(re.findall(r'Lcom/android/server/wm/[\w/$]+;',txt))

dn=idx(DONOR); c3=idx(C3)
uni=dict(c3)
for r in OTHER:
    for k,v in idx(r).items(): uni.setdefault(k,v)
ext=set(json.load(open(r"D:\灵动窗口_5200\work\cls_index.json"))["svc"])
UNI=set(uni)|ext

# ---------- 1) 目标类集合：相关领域里有缺口的 donor 类
targets=[c for c in dn if area(c) and c not in ext]
need={}; missing_cls=set()
for c in targets:
    dm,df=parse(dn[c])
    if c not in uni:
        missing_cls.add(c); continue
    pm,pf=parse(uni[c])
    mm=[k for k in dm if k not in pm]
    if mm: need[c]=(dm,df,pm,pf,mm)

# ---------- 2) 依赖闭包：方法里引用的、两包都不存在的 donor 类，一并搬
copy=set(missing_cls)
changed=True
while changed:
    changed=False
    for c in list(copy):
        if c not in dn: continue
        for t in type_refs(open(dn[c],encoding='utf-8',errors='replace').read()):
            if t not in UNI and t in dn and t not in copy:
                copy.add(t); changed=True
    for c in list(need):
        dm,df,pm,pf,mm=need[c]
        for k in mm:
            for t in type_refs(dm[k]):
                if t not in UNI and t in dn and t not in copy:
                    copy.add(t); changed=True
print("搬整类 %d 个；回填类 %d 个 / 方法 %d"%(len(copy),len(need),sum(len(v[4]) for v in need.values())))
if len(sys.argv)>1 and sys.argv[1]=='apply':
    os.makedirs(BACKUP,exist_ok=True)
    addlines=0;newfiles=0;report=[]
    for c in sorted(copy):
        rel=dn[c][len(DONOR)+1:]; dst=os.path.join(C3,rel)
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        txt=open(dn[c],encoding='utf-8',errors='replace').read()
        open(dst,'w',encoding='utf-8').write(txt)
        newfiles+=1; addlines+=txt.count('\n')+1
        report.append(("NEW",c,txt.count('\n')+1,0))
    for c in sorted(need):
        dm,df,pm,pf,mm=need[c]
        src=uni[c]; rel=src[len(C3)+1:] if src.startswith(C3) else None
        if not rel:  # 该类的实际文件在 c1/c2/c4，不能在此改
            report.append(("SKIP-OTHERDEX",c,len(mm),0)); continue
        bk=os.path.join(BACKUP,rel); os.makedirs(os.path.dirname(bk),exist_ok=True)
        if not os.path.exists(bk): open(bk,'w',encoding='utf-8').write(open(src,encoding='utf-8',errors='replace').read())
        txt=open(src,encoding='utf-8',errors='replace').read()
        addf=[v+'\n' for k,v in df.items() if k not in pf and k.split(':')[0] not in {x.split(':')[0] for x in pf}]
        addm=[dm[k]+'\n' for k in mm]
        # 自身字段引用补齐（只在缺字段时）
        body='\n'.join(addm)
        for fname in set(re.findall(re.escape(c)+r'->([\w$]+):',body)):
            if not any(x.split(':')[0]==fname for x in list(df.values())+addf):
                for k,v in df.items():
                    if k.split(':')[0]==fname: addf.append(v+'\n');break
        if not txt.endswith('\n'): txt+='\n'
        newtxt=txt+'\n'+''.join(addf)+''.join(addm)
        open(src,'w',encoding='utf-8').write(newtxt)
        dl=len(newtxt.split('\n'))-len(txt.split('\n'))
        addlines+=dl
        report.append(("PATCH",c,len(addm),dl))
    json.dump(report,open(r"D:\灵动窗口_5200\work\splice_applied.json","w"))
    print("已写入：新增文件 %d，回填类 %d，总新增行 %d"%(newfiles,len([r for r in report if r[0]=='PATCH']),addlines))
    print("备份目录:",BACKUP)
else:
    print("干跑结束（加 apply 参数执行）")