# -*- coding: utf-8 -*-
import os,re,sys,json,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
OTHER=[r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
BACKUP=r"D:\灵动窗口_5200\work\backup\splice_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
REF=re.compile(r'(L[\w/$]+;)->([\w$<>]+)(\(([^)]*)\)(\S+)|:(\S+))')
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
def struct(path):
    methods={};fields={};i=0
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    cur=None;buf=[]
    while i<len(L):
        s=L[i].strip()
        if cur is not None:
            buf.append(L[i])
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); k=sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')
                methods[k]='\n'.join(buf); cur=None;buf=[]
        elif s.startswith('.method'): cur=s; buf=[L[i]]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip()
            fields[nm+':'+typ]=s
        i+=1
    return methods,fields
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
def refs(txt):
    for m in REF.finditer(txt):
        yield m.group(1),m.group(2),m.group(4) or '',m.group(5),m.group(6)
def resolve(cls,name,args,ret,ftype,known,added_methods,added_fields):
    if cls in added_methods:
        ms=added_methods[cls]; fs=added_fields.get(cls,set())
    elif cls in known:
        ms,fs=known[cls]
    else:
        return True
    if ftype is not None: return name+':'+ftype in fs
    return (name+'('+(args or '').replace(' ','')+')'+ret) in ms

dn=idx(DONOR); c3=idx(C3)
uni=dict(c3)
for r in OTHER:
    for k,v in idx(r).items(): uni.setdefault(k,v)
svc=set(json.load(open(r"D:\灵动窗口_5200\work\cls_index.json"))["svc"])
UNI=set(uni)|svc
known={c:struct(p) for c,p in uni.items()}
# 1) 整类缺失 + 传递依赖
miss=sorted({c for c in dn if area(c) and c not in UNI})
copy=set(); q=list(miss)
while q:
    c=q.pop()
    if c in copy or c in UNI or c not in dn: continue
    copy.add(c)
    for t,_,_,_,_ in [(a,b,c_,d,e) for a,b,c_,d,e in refs(open(dn[c],encoding='utf-8',errors='replace').read())]:
        if t not in UNI and t in dn and t not in copy: q.append(t)
# 2) 方法回填计划 + 引用闸门
plan=collections.OrderedDict(); skipped=[]; reasons=collections.Counter()
for c in sorted(dn):
    if not area(c) or c not in uni: continue
    dm,df=struct(dn[c]); pm,pf=struct(uni[c])
    want=[k for k in dm if k not in pm]
    if not want: continue
    added_m=dict(known[c][0]); added_m.update({k:'' for k in want})
    af=set(known[c][1])
    for k,v in df.items(): af.add(k)
    # 字段补齐
    addf=[v for k,v in df.items() if k not in known[c][1]]
    okm=[]
    for k in list(want):
        bad=None
        for cls,nm,a,r,ft in refs(dm[k]):
            if not resolve(cls,nm,a,r,ft,known,added_m,{c:af}):
                bad=(cls,nm,ft if ft else a)
                break
        if bad: reasons['ref:'+bad[0].split('/')[-1]]+=1; skipped.append((c,k,bad))
        else: okm.append(k)
    if okm: plan[c]=(df,addf,okm,[k for k in want if k not in okm])
tot=sum(len(v[2]) for v in plan.values())
byarea=collections.Counter(); 
for c,v in plan.items(): byarea[area(c)]+=len(v[2])
print("整类搬运 %d（种子 %d）"%(len(copy),len(miss)))
print("方法回填 %d 个类 / %d 个方法；跳过 %d 个方法"%(len(plan),tot,len(skipped)))
print("分领域:",dict(byarea))
print("跳过原因 Top10:",reasons.most_common(10))
if len(sys.argv)>1 and sys.argv[1]=='apply':
    os.makedirs(BACKUP,exist_ok=True); rep=[]; nl=0
    for c in sorted(copy):
        rel=dn[c][len(DONOR)+1:]; dst=os.path.join(C3,rel)
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        t=open(dn[c],encoding='utf-8',errors='replace').read()
        open(dst,'w',encoding='utf-8').write(t); nl+=t.count('\n')+1
        rep.append({"op":"new","cls":c,"file":rel,"lines":t.count('\n')+1})
    for c,(df,addf,okm,_) in plan.items():
        src=uni[c]
        if not src.startswith(C3):
            rep.append({"op":"skip_otherdex","cls":c,"methods":len(okm)}); continue
        rel=src[len(C3)+1:]; bk=os.path.join(BACKUP,rel)
        os.makedirs(os.path.dirname(bk),exist_ok=True)
        old=open(src,encoding='utf-8',errors='replace').read()
        if not os.path.exists(bk): open(bk,'w',encoding='utf-8').write(old)
        new=old
        if not new.endswith('\n'): new+='\n'
        dm=struct(dn[c])[0]
        add=''
        for f in addf: add+=f.rstrip('\n').strip()+'\n' if False else f.rstrip('\n')+'\n'
        for k in okm: add+=dm[k].rstrip('\n')+'\n'
        new=new+'\n'+add
        open(src,'w',encoding='utf-8').write(new)
        d=len(new.split('\n'))-len(old.split('\n')); nl+=d
        rep.append({"op":"patch","cls":c,"file":rel,"methods":len(okm),"fields":len(addf),"delta":d})
    json.dump(rep,open(r"D:\灵动窗口_5200\work\splice_applied.json","w"),ensure_ascii=False,indent=1)
    print("已写入 新增类 %d / 回填类 %d / 总新增行 %d"%(len(copy),len([r for r in rep if r['op']=='patch']),nl))
else:
    print("（干跑）")