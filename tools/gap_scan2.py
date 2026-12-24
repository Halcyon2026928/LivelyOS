# -*- coding: utf-8 -*-
import os, re, collections, json
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
OUT=r"D:\灵动窗口_5200\work\gap_scan2.txt"

CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def norm_m(line):
    s=line.strip()
    s=re.sub(r'^(public|private|protected|static|final|synthetic|abstract|declared-synchronized|constructor|varargs|native|bridge|volatile|transient|\s)+','',s)
    return s.replace(' ','')

def scan(root):
    data={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            cls=None; meths=[]; flds=[]; cur=None; body=0; bodies={}
            with open(p,encoding='utf-8',errors='replace') as fh:
                for ln in fh:
                    s=ln.rstrip('\n'); st=s.strip()
                    if cls is None:
                        m=CLS.match(st)
                        if m: cls=m.group(1)
                        continue
                    if st.startswith('.method'):
                        cur=norm_m(st[7:]); meths.append(cur); body=0; continue
                    if cur is not None:
                        if st=='.end method': bodies[cur]=body; cur=None; continue
                        if st=='' or st[0:1]=='.': continue
                        body+=1; continue
                    if st.startswith('.field'):
                        flds.append(st[6:].strip().replace(' ',''))
            if cls: data[cls]={'f':p,'m':meths,'fl':flds,'b':bodies}
    return data
d=scan(DONOR); p=scan(PORT)

AREA=[('手势拦截', r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|OplusInputMonitor|GlobalDragAndDrop|TouchRegion)'),
      ('输入法',   r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转', r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio|OplusZoomDisplayOrientation)'),
      ('灵动窗口本体', r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|FlexibleTask|OplusFlexible)')]
def area(cls):
    n=cls.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
SYNTH=re.compile(r'\$\$(ExternalSyntheticLambda|Lambda\$)|^\$\$')
def real(cls):
    n=cls.split('/')[-1]
    return not re.search(r'\$\$ExternalSyntheticLambda|\$\$Lambda\$', n)

donor_rel={k for k in d if area(k)}
port_rel={k for k in p if area(k)}
missing=[k for k in donor_rel-port_rel]
missing_real=[k for k in missing if real(k)]
missing_synth=[k for k in missing if not real(k)]
extra=[k for k in port_rel-donor_rel]

L=[]
L.append("# 5200 移植 vs A16官方(realme UI7) classes3 全量比对")
L.append("")
L.append("| 项 | 数值 |")
L.append("|---|---|")
L.append("| 官方类总数 | %d |"%len(d))
L.append("| 移植类总数 | %d |"%len(p))
L.append("| 官方·相关类 | %d |"%len(donor_rel))
L.append("| 移植·相关类 | %d |"%len(port_rel))
L.append("| 整类缺失(含合成lambda) | %d |"%len(missing))
L.append("| 整类缺失(实体类) | **%d** |"%len(missing_real))
L.append("| 移植多出(官方无) | %d |"%len(extra))

L.append("")
L.append("## 一、按领域：实体类缺失")
cnt=collections.Counter(area(k) for k in missing_real)
for a,_ in AREA:
    L.append("- %-8s %d"%(a,cnt.get(a,0)))
L.append("- 合成 lambda/内部自动化类（不算独立源码文件）：%d"%len(missing_synth))

for a,_ in AREA:
    grp=sorted([k for k in missing_real if area(k)==a])
    if not grp: continue
    L.append("")
    L.append("### %s 缺 %d 个实体类"%(a,len(grp)))
    for k in grp: L.append("    %s"%k)

# 方法缺失
L.append("")
L.append("## 二、类在、方法缺（双方都有的类）")
rows=[]; tot=0
for k in sorted(donor_rel & port_rel):
    miss=set(d[k]['m'])-set(p[k]['m'])
    if miss:
        rows.append((len(miss),k,sorted(miss))); tot+=len(miss)
rows.sort(reverse=True)
per=collections.Counter()
for c,k,_ in rows: per[area(k)]+=c
L.append("涉及类 %d 个，缺失方法 %d 个"%(len(rows),tot))
for a,_ in AREA: L.append("- %-8s 缺方法 %d"%(a,per.get(a,0)))
L.append("")
for c,k,ms in rows[:25]:
    L.append("- **%s** 缺 %d"%(k,c))
    for m in ms[:8]: L.append("      %s"%m)
    if len(ms)>8: L.append("      ... 其余 %d"%(len(ms)-8))

# 空壳方法
L.append("")
L.append("## 三、方法在、实现是空壳（官方≥25条指令 vs 移植≤8条）")
stub=[]
for k in sorted(donor_rel & port_rel):
    for m,db in d[k]['b'].items():
        pb=p[k]['b'].get(m)
        if pb is not None and db>=25 and pb<=8: stub.append((db,pb,k,m))
stub.sort(reverse=True)
per2=collections.Counter(area(x[2]) for x in stub)
L.append("共 %d 处"%len(stub))
for a,_ in AREA: L.append("- %-8s %d"%(a,per2.get(a,0)))
L.append("")
for db,pb,k,m in stub[:30]:
    L.append("- %s :: %s  (官方%d条 / 移植%d条)"%(k,m,db,pb))

# 断链
L.append("")
L.append("## 四、断链：移植相关类引用但树里不存在的类型")
ref=re.compile(r'L[\w/$]+;')
mt=collections.Counter()
for k in port_rel:
    try: txt=open(p[k]['f'],encoding='utf-8',errors='replace').read()
    except Exception: continue
    for t in set(ref.findall(txt)):
        if t not in p: mt[t]+=1
L.append("断链类型 %d 个"%len(mt))
for t,c in mt.most_common(30): L.append("- %s（被 %d 处引用）"%(t,c))

open(OUT,'w',encoding='utf-8').write("\n".join(L))
print("\n".join(L[:60]))