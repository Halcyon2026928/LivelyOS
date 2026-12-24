# -*- coding: utf-8 -*-
import os,re,collections,json
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
M=re.compile(r'^\s*\.method\s+(.*)$')
def index(root):
    d={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'):continue
            p=os.path.join(dp,f); cls=None
            with open(p,encoding='utf-8',errors='replace') as fh:
                for ln in fh:
                    s=ln.strip()
                    if cls is None:
                        m=CLS.match(s)
                        if m: cls=m.group(1)
                        continue
                    if s.startswith('.method'): break
            if cls and cls not in d: d[cls]=p
    return d
def methods(p):
    r=[]
    with open(p,encoding='utf-8',errors='replace') as fh:
        for ln in fh:
            if ln.startswith('.method'): r.append(ln.strip()[7:].strip())
    return r
dn=index(DONOR); pn=index(PORT)
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
bad=re.compile(r'\$\$ExternalSyntheticLambda|\$r8\$lambda\$|-\$\$Nest\$|^lambda\$|^access\$')
gutted=[];div=[];miss_cls=[];calls={}
for c in sorted(dn):
    a=area(c)
    if not a: continue
    if c not in pn:
        if not bad.search(c): miss_cls.append((a,c,dn[c]))
        continue
    dm=[m for m in methods(dn[c]) if not bad.search(m.split('(')[0])]
    pm=set(methods(pn[c]))
    mm=[m for m in dm if m not in pm]
    if not mm: continue
    ld=sum(1 for _ in open(dn[c],encoding='utf-8',errors='replace'))
    lp=sum(1 for _ in open(pn[c],encoding='utf-8',errors='replace'))
    rec=(a,c,len(mm),ld,lp)
    if lp < ld*0.8: gutted.append(rec)
    else: div.append(rec)
print("待新增整类: %d"%len(miss_cls))
print("被掏空类(可整体回填) : %d 类, 缺方法 %d"%(len(gutted),sum(x[2] for x in gutted)))
print("C17 分歧类(需谨慎)   : %d 类, 缺方法 %d"%(len(div),sum(x[2] for x in div)))
print("\n掏空类 Top20:")
for a,c,n,ld,lp in sorted(gutted,key=lambda x:-x[2])[:20]:
    print("  %-8s %s 缺%d  donor %d 行 / port %d 行"%(a,c.split('/')[-1],n,ld,lp))
print("\n分歧类 Top15 (port行数/缺方法):")
for a,c,n,ld,lp in sorted(div,key=lambda x:-x[2])[:15]:
    print("  %-8s %s 缺%d  donor %d / port %d"%(a,c.split('/')[-1],n,ld,lp))
json.dump({"gutted":[list(x) for x in gutted],"div":[list(x) for x in div],"miss":[list(x) for x in miss_cls]},open(r"D:\灵动窗口_5200\work\splice_plan.json","w"))