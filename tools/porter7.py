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
                sig=buf[0].strip()[7:].strip(); m[sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')]='\n'.join(buf); cur=None
        elif s.startswith('.method'): cur=s;buf=[ln.rstrip('\n')]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip(); f[nm+':'+typ]=ln.rstrip('\n')
    return m,f
dn,c3,known=pickle.load(open(r"D:\灵动窗口_5200\work\struct_cache.pkl","rb"))
paths={}
for dp,_,fs in os.walk(C3):
    for f in fs:
        if f.endswith('.smali'):
            p=os.path.join(dp,f)
            for ln in open(p,encoding='utf-8',errors='replace'):
                s=ln.strip()
                if s.startswith('.class'):
                    mm=re.search(r'(L[^;]+;)\s*$',s)
                    if mm: paths[mm.group(1)]=p
                    break
cand={};body={};pstat={};sk=collections.Counter();supdiff=0
for c,p in paths.items():
    if not area(c) or c not in dn: continue
    dpath=os.path.join(DONOR,c[1:-1]+'.smali')
    dm,df=parse(dpath); pm,pf=parse(p)
    want=[k for k in dm if k not in pm]
    if not want: continue
    ds=head(dpath); ps=head(p)
    if ds!=ps: supdiff+=1
    keep=set()
    for k in want:
        nm=k.split('(')[0]
        if nm in ('<init>','<clinit>'): sk['ctor']+=1; continue
        if ds!=ps and 'invoke-super' in dm[k]: sk['invoke-super']+=1; continue
        keep.add(k)
    if keep:
        cand[c]=set(keep); body[c]=dm; pstat[c]=(df,pm,pf)
addm={c:set(v) for c,v in cand.items()}
addf={c:set(k for k in pstat[c][0] if k not in pstat[c][2]) for c in cand}
def resolv(cls,nm,a,r,ft):
    if cls in addm:
        ms=set(known[cls][0])|addm[cls] if cls in known else set(addm[cls])
        fs=set(known[cls][1]) if cls in known else set()
        fs=fs|addf.get(cls,set())
    elif cls in known: ms,fs=known[cls]
    else: return True
    if ft is not None: return nm+':'+ft in fs
    return (nm+'('+a.replace(' ','')+')'+r) in ms
while True:
    removed=0
    for c in list(cand):
        keep=set()
        for k in cand[c]:
            ok=True
            for mm in REF.finditer(body[c][k]):
                if not resolv(mm.group(1),mm.group(2),mm.group(4) or '',mm.group(5),mm.group(6)): ok=False;break
            if ok: keep.add(k)
        removed+=len(cand[c])-len(keep); cand[c]=keep; addm[c]=keep
    if not removed: break
cand={c:v for c,v in cand.items() if v}
print("父类不一致类 %d；回填 %d 类 %d 方法；跳过 %s"%(supdiff,len(cand),sum(len(v) for v in cand.values()),dict(sk)))
os.makedirs(BACKUP,exist_ok=True); rep=[];tot=0
for c,v in cand.items():
    src=paths[c]; rel=os.path.relpath(src,C3); bk=os.path.join(BACKUP,rel)
    os.makedirs(os.path.dirname(bk),exist_ok=True)
    old=open(src,encoding='utf-8',errors='replace').read(); open(bk,'w',encoding='utf-8').write(old)
    df,pm,pf=pstat[c]
    addf2=[x for k,x in df.items() if k not in pf]
    new=(old if old.endswith('\n') else old+'\n')+'\n'
    new+=''.join(x+'\n' for x in addf2)+''.join(body[c][k]+'\n' for k in sorted(v))
    open(src,'w',encoding='utf-8').write(new)
    d=len(new.split('\n'))-len(old.split('\n'));tot+=d
    rep.append({"file":rel,"cls":c,"methods":len(v),"fields":len(addf2),"delta":d})
json.dump(rep,open(r"D:\灵动窗口_5200\work\splice2_applied.json","w"),ensure_ascii=False,indent=1)
print("写入 %d 类，新增 %d 行"%(len(rep),tot))
big=sorted(rep,key=lambda x:-x['methods'])[:10]
for x in big: print("  %-50s +%d 方法 +%d 行"%(x['cls'].split('/')[-1],x['methods'],x['delta']))