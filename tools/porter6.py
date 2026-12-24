# -*- coding: utf-8 -*-
import os,re,pickle,json,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
BACKUP=r"D:\灵动窗口_5200\work\backup\splice2_20261214"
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
def head(p):
    sup=None
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if s.startswith('.super '): return s.split()[1]
        if s.startswith('.field') or s.startswith('.method'): break
    return None
def parse(p):
    m={};f={};cur=None;buf=[]
    for ln in open(p,encoding='utf-8',errors='replace'):
        s=ln.strip()
        if cur is not None:
            buf.append(ln.rstrip('\n'))
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); m[sig[sig.rfind(' ',0,sig.find('(') )+1:].replace(' ','')]='\n'.join(buf); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln.rstrip('\n')]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip(); f[nm+':'+typ]=ln.rstrip('\n')
    return m,f
dn,c3,known=pickle.load(open(r"D:\灵动窗口_5200\work\struct_cache.pkl","rb"))
# 端口路径 -> 结构：known 是干净态（回滚后一致），但需按类名定位文件
paths={}
for dp,_,fs in os.walk(C3):
    for f in fs:
        if f.endswith('.smali'):
            p=os.path.join(dp,f); cls=None
            for ln in open(p,encoding='utf-8',errors='replace'):
                s=ln.strip()
                if s.startswith('.class'):
                    mm=re.search(r'(L[^;]+;)\s*$',s)
                    if mm: cls=mm.group(1)
                    break
            if cls: paths[cls]=p
cand={};sk=collections.Counter();supdiff=0
for c,p in paths.items():
    if not area(c) or c not in dn: continue
    dm,df=parse(os.path.join(DONOR,c[1:-1]+'.smali'))
    pm,pf=parse(p)
    want=[k for k in dm if k not in pm]
    if not want: continue
    ds=head(os.path.join(DONOR,c[1:-1]+'.smali')); ps=head(p)
    supdiff += 1 if ds!=ps else 0
    added_m=dict(pm); added_m.update({k:'' for k in want})
    af=set(pf)|set(df)
    ok=[]
    for k in want:
        nm=k.split('(')[0]
        if nm in ('<init>','<clinit>'): sk['ctor']+=1; continue
        body=dm[k]
        if ds!=ps and 'invoke-super' in body: sk['invoke-super']+=1; continue
        bad=False
        for mm in REF.finditer(body):
            cls,n2,a,r,ft=mm.group(1),mm.group(2),mm.group(4) or '',mm.group(5),mm.group(6)
            if cls in known: ms,fs2=known[cls]
            elif cls==c: ms,fs2=set(added_m),af
            else: continue
            if ft is not None:
                if n2+':'+ft not in fs2: bad=True;break
            else:
                if (n2+'('+a.replace(' ','')+')'+r) not in ms: bad=True;break
        if bad: sk['ref']+=1; continue
        ok.append(k)
    if ok: cand[c]=(df,pf,ok)
print("父类不一致的类: %d"%supdiff)
print("回填 %d 类 %d 方法；跳过 %s"%(len(cand),sum(len(v[2]) for v in cand.values()),dict(sk)))
os.makedirs(BACKUP,exist_ok=True)
rep=[];total=0
for c,(df,pf,ok) in cand.items():
    src=paths[c]; rel=os.path.relpath(src,C3)
    bk=os.path.join(BACKUP,rel); os.makedirs(os.path.dirname(bk),exist_ok=True)
    old=open(src,encoding='utf-8',errors='replace').read()
    open(bk,'w',encoding='utf-8').write(old)
    addf=[v for k,v in df.items() if k not in pf]
    new=old if old.endswith('\n') else old+'\n'
    new+='\n'+''.join(x+'\n' for x in addf)+''.join(dm_bodies[k]+'\n' for k in ok)
    open(src,'w',encoding='utf-8').write(new)
    d=len(new.split('\n'))-len(old.split('\n')); total+=d
    rep.append({"file":rel,"cls":c,"methods":len(ok),"fields":len(addf),"delta":d})
json.dump(rep,open(r"D:\灵动窗口_5200\work\splice2_applied.json","w"),ensure_ascii=False,indent=1)
print("写入 %d 类，新增 %d 行"%(len(rep),total))