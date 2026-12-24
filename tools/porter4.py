# -*- coding: utf-8 -*-
import os,re,sys,json,collections,pickle
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3=r"D:\灵动窗口_5200\work\c3_dep_20261214"
OTHER=[r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
CACHE=r"D:\灵动窗口_5200\work\struct_cache.pkl"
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
    L=open(path,encoding='utf-8',errors='replace').read().split('\n')
    methods={};fields={};cur=None;buf=[]
    for ln in L:
        s=ln.strip()
        if cur is not None:
            buf.append(ln)
            if s=='.end method':
                sig=buf[0].strip()[7:].strip(); methods[sig[sig.rfind(' ',0,sig.find('('))+1:].replace(' ','')]='\n'.join(buf); cur=None
        elif s.startswith('.method'): cur=s; buf=[ln]
        elif s.startswith('.field'):
            nm=s.split(':',1)[0].split()[-1]; typ=s.split(':',1)[1].split('=')[0].strip(); fields[nm+':'+typ]=s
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
if os.path.exists(CACHE):
    dn,c3,known= pickle.load(open(CACHE,'rb'))
else:
    dn=idx(DONOR); c3=idx(C3)
    uni=dict(c3)
    for r in OTHER:
        for k,v in idx(r).items(): uni.setdefault(k,v)
    known={c:struct(p) for c,p in uni.items()}
    pickle.dump((dn,c3,known),open(CACHE,'wb'))
uni=dict(c3)
for r in OTHER:
    for k,v in idx(r).items(): uni.setdefault(k,v)
svc=set(json.load(open(r"D:\灵动窗口_5200\work\cls_index.json"))["svc"])
UNI=set(uni)|svc
# 整类搬运
miss=[c for c in dn if area(c) and c not in UNI]
copy=set(); q=list(miss)
while q:
    c=q.pop()
    if c in copy or c in UNI or c not in dn: continue
    copy.add(c)
    for m in REF.finditer(open(dn[c],encoding='utf-8',errors='replace').read()):
        t=m.group(1)
        if t not in UNI and t in dn and t not in copy: q.append(t)
# 方法候选
cand={}; dms={}
for c in sorted(dn):
    if not area(c) or c not in uni: continue
    dm,df=struct(dn[c]); pm,pf=known[c]
    w=[k for k in dm if k not in pm]
    if w: cand[c]=set(w); dms[c]=(dm,df)
addm={c:set() for c in cand}; addf={}
for c in cand: addf[c]=set(k for k in dms[c][1] if k not in known[c][1])
def resolvable(cls,nm,a,r,ft):
    if cls in addm:
        ms=set(known.get(cls,({},{}))[0])|addm[cls]
        fs=set(known.get(cls,({},{}))[1])|addf.get(cls,set())
    elif cls in known:
        ms,fs=known[cls][0],known[cls][1]
    else:
        return True
    if ft is not None: return nm+':'+ft in fs
    return (nm+'('+(a or '').replace(' ','')+')'+r) in ms
it=0
while True:
    it+=1; removed=0
    for c in list(cand):
        keep=set()
        for k in cand[c]:
            ok=True
            for m in REF.finditer(dms[c][0][k]):
                if not resolvable(m.group(1),m.group(2),m.group(4) or '',m.group(5),m.group(6)):
                    ok=False; break
            if ok: keep.add(k)
        if keep!=cand[c]:
            removed+=len(cand[c])-len(keep); cand[c]=keep; addm[c]=keep
    if not removed: break
cand={c:v for c,v in cand.items() if v}
tot=sum(len(v) for v in cand.values()); by=collections.Counter()
for c,v in cand.items(): by[area(c)]+=len(v)
print("迭代 %d 轮"%(it-1))
print("整类搬运 %d / 回填 %d 类 %d 方法 / 仍缺 %d"%(len(copy),len(cand),tot,sum(1 for c in dms for k in dms[c][0] if c in known and k not in known[c][0] and (c not in cand or k not in cand[c]))))
print("分领域:",dict(by))
print("Top12:")
for c,v in sorted(cand.items(),key=lambda x:-len(x[1]))[:12]:
    print("  %-56s +%d"%(c.split('/')[-1],len(v)))
pickle.dump({"copy":sorted(copy),"plan":{c:sorted(v) for c,v in cand.items()}},open(r"D:\灵动窗口_5200\work\splice_final.pkl","wb"))