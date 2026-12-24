# -*- coding: utf-8 -*-
import os, re, collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORTS=[r"D:\灵动窗口_5200\work\c3_dep_20261214", r"D:\灵动窗口_5200\work\port_c4", r"D:\灵动窗口_5200\work\port_c5"]
OUT=r"D:\灵动窗口_5200\work\gap_scan3.txt"

CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def norm_m(line):
    s=line.strip()
    s=re.sub(r'^(public|private|protected|static|final|synthetic|abstract|declared-synchronized|constructor|varargs|native|bridge|volatile|transient|\s)+','',s)
    return s.replace(' ','')
def scan(roots):
    data={}
    for root in roots:
        for dp,_,fs in os.walk(root):
            for f in fs:
                if not f.endswith('.smali'): continue
                p=os.path.join(dp,f)
                cls=None; meths=[]; flds=[]; cur=None; body=0; bodies={}
                with open(p,encoding='utf-8',errors='replace') as fh:
                    for ln in fh:
                        st=ln.strip()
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
                        if st.startswith('.field'): flds.append(st[6:].strip().replace(' ',''))
                if cls and cls not in data: data[cls]={'f':p,'m':meths,'fl':flds,'b':bodies}
    return data
d=scan([DONOR]); p=scan(PORTS)

AREA=[('手势拦截', r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',   r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转', r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体', r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
SYN=re.compile(r'\$\$ExternalSyntheticLambda|\$\$Lambda\$|\$r8\$lambda\$|-\$\$Nest\$|^lambda\$|^access\$')
def synth_cls(c): return bool(re.search(r'\$\$ExternalSyntheticLambda|\$\$Lambda\$', c.split('/')[-1]))
def synth_m(m): return bool(SYN.search(m))

dr={k for k in d if area(k)}; pr={k for k in p if area(k)}
miss=sorted(dr-pr)
miss_real=[k for k in miss if not synth_cls(k)]

L=[]
L.append("# 5200移植 vs A16官方 classes3 全量比对（合并 classes3/4/5）")
L.append("")
L.append("官方类 %d / 移植类 %d（含 classes4 100、classes5 1）"%(len(d),len(p)))
L.append("相关类：官方 %d / 移植 %d"%(len(dr),len(pr)))
L.append("整类缺失：%d（其中实体类 %d）"%(len(miss),len(miss_real)))
cnt=collections.Counter(area(k) for k in miss_real)
for a,_ in AREA: L.append("  - %-8s %d"%(a,cnt.get(a,0)))

L.append("")
L.append("## 一、实体类缺失清单")
for a,_ in AREA:
    grp=[k for k in miss_real if area(k)==a]
    if not grp: continue
    L.append("### %s（%d）"%(a,len(grp)))
    for k in grp: L.append("    "+k)

# 方法缺失（剔除合成）
L.append("")
L.append("## 二、同名类里缺方法（剔除 lambda/Nest/access 合成方法）")
rows=[]; tot=0; per=collections.Counter()
for k in sorted(dr & pr):
    dm={m for m in d[k]['m'] if not synth_m(m)}
    pm={m for m in p[k]['m'] if not synth_m(m)}
    missm=sorted(dm-pm)
    if missm:
        rows.append((len(missm),k,missm)); tot+=len(missm); per[area(k)]+=len(missm)
rows.sort(reverse=True)
L.append("涉及类 %d，缺方法 %d"%(len(rows),tot))
for a,_ in AREA: L.append("  - %-8s %d"%(a,per.get(a,0)))
L.append("")
for c,k,ms in rows[:20]:
    L.append("- %s  缺%d"%(k,c))
    for m in ms[:10]: L.append("      "+m)
    if len(ms)>10: L.append("      ...其余 %d"%(len(ms)-10))

# 空壳
L.append("")
L.append("## 三、空壳方法（官方≥25条 vs 移植≤8条）")
stub=[]
for k in sorted(dr & pr):
    for m,db in d[k]['b'].items():
        if synth_m(m): continue
        pb=p[k]['b'].get(m)
        if pb is not None and db>=25 and pb<=8: stub.append((db,pb,k,m))
stub.sort(reverse=True)
L.append("共 %d 处"%len(stub))
for db,pb,k,m in stub: L.append("  - %s :: %s (官方%d/移植%d)"%(k,m,db,pb))

# 断链：只查 wm 包内的类型
L.append("")
L.append("## 四、断链（只统计 com/android/server/wm 及子包）")
ref=re.compile(r'Lcom/android/server/wm/[\w/$]+;')
mt=collections.Counter()
for k in pr:
    try: txt=open(p[k]['f'],encoding='utf-8',errors='replace').read()
    except Exception: continue
    for t in set(ref.findall(txt)):
        if t not in p: mt[t]+=1
L.append("断链类型 %d 个"%len(mt))
for t,c in mt.most_common(60): L.append("  - %s（%d处）"%(t,c))

open(OUT,'w',encoding='utf-8').write("\n".join(L))
print("\n".join(L[:45]))