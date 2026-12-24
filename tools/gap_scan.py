# -*- coding: utf-8 -*-
import os, re, json, collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
OUT=r"D:\灵动窗口_5200\work\gap_scan.txt"

CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
MTH=re.compile(r'^\.method\s+(.+)$')
FLD=re.compile(r'^\.field\s+(.+)$')

def norm_m(line):
    # e.g. "public onPointerEvent(Landroid/view/MotionEvent;)V"
    s=line.strip()
    s=re.sub(r'^[a-z\- ]+','',s)   # strip access flags
    return s.replace(' ','')

def scan(root):
    data={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.smali'): continue
            p=os.path.join(dp,f)
            cls=None; meths=[]; flds=[]; cur=None; body=0; bodies={}
            try:
                with open(p,encoding='utf-8',errors='replace') as fh:
                    for ln in fh:
                        s=ln.rstrip('\n')
                        if cls is None:
                            m=CLS.match(s.strip())
                            if m: cls=m.group(1); continue
                        st=s.strip()
                        if st.startswith('.method'):
                            m=MTH.match(st)
                            if m: cur=norm_m(m.group(1)); meths.append(cur); body=0
                            continue
                        if cur is not None:
                            if st=='.end method':
                                bodies[cur]=body; cur=None; continue
                            if st=='' or st.startswith('.line') or st.startswith('.local') or st.startswith('.end local') or st.startswith('.restart local') or st.startswith('.param') or st.startswith('.prologue') or st.startswith('.annotation') or st.startswith('.end annotation') or st.startswith('.source'):
                                continue
                            body+=1
                            continue
                        if st.startswith('.field'):
                            m=FLD.match(st)
                            if m: flds.append(m.group(1).replace(' ',''))
            except Exception as e:
                continue
            if cls: data[cls]={'f':p,'m':meths,'fl':flds,'b':bodies}
    return data

d=scan(DONOR); p=scan(PORT)
print("donor类=%d port类=%d"%(len(d),len(p)))

AREAS=[('手势拦截',r'Gesture|InputDispatcher|InputMonitor|InputConsumer|Swipe|EdgeTouch|GlobalDragAndDrop|TouchRegion'),
       ('输入法',r'Ime|InputMethod|SoftInput|Keyboard|InputTarget'),
       ('横竖屏旋转',r'Orientation|Rotation|Square|Rotate|BracketMode|PocketStudio'),
       ('灵动窗口本体',r'Flexible|Zoom|FloatHandle|Lively|Putt|Caption|Mini|Capsule|Dock|Pocket'),
      ]
def area(name):
    n=name.split('/')[-1]
    for a,rx in AREAS:
        if re.search(rx,n,re.I): return a
    return '其它'

def related(name):
    return area(name)!='其它'

donor_rel={k for k in d if related(k)}
port_rel={k for k in p if related(k)}
missing=sorted(donor_rel-port_rel)
extra=sorted(port_rel-donor_rel)

lines=[]
lines.append("# 全量比对：A16官方(realme UI7) classes3  vs  5200移植 classes3")
lines.append("donor类=%d  port类=%d  donor相关类=%d  port相关类=%d"%(len(d),len(p),len(donor_rel),len(port_rel)))
lines.append("")
lines.append("## A. 整类缺失（官方有、移植树里根本没有该文件）: %d"%len(missing))
byarea=collections.Counter(area(k) for k in missing)
for a,c in byarea.most_common(): lines.append("   %-12s %d"%(a,c))
for a,_ in AREAS+[('其它',None)]:
    grp=[k for k in missing if area(k)==a]
    if not grp: continue
    lines.append("")
    lines.append("### [%s] 缺 %d 个"%(a,len(grp)))
    for k in grp: lines.append("   %s"%k)

lines.append("")
lines.append("## B. 移植树多出来的相关类（官方A16没有）: %d"%len(extra))
for k in extra[:80]: lines.append("   %s"%k)

# 方法级
lines.append("")
lines.append("## C. 类在、方法缺（逐类统计，按缺失数排序）")
rows=[]
tot_missing=0
stub=[]
for k in sorted(donor_rel & port_rel):
    dm=set(d[k]['m']); pm=set(p[k]['m'])
    miss=dm-pm
    if miss:
        rows.append((len(miss),k,sorted(miss)))
        tot_missing+=len(miss)
    # stub: 同名方法，donor 有实质指令，port 近乎空
    for m in (dm & pm):
        db=d[k]['b'].get(m,0); pb=p[k]['b'].get(m,0)
        if db>=25 and pb<=8:
            stub.append((db,pb,k,m))
rows.sort(reverse=True)
lines.append("涉及类=%d  缺失方法总数=%d"%(len(rows),tot_missing))
for cnt,k,ms in rows[:60]:
    lines.append("")
    lines.append("%-90s 缺%d"%(k,cnt))
    for m in ms[:14]: lines.append("      - %s"%m)
    if len(ms)>14: lines.append("      ... 其余%d个"%((len(ms)-14)))

lines.append("")
lines.append("## D. 方法在但实现是空壳（donor≥25条指令，移植≤8条）: %d 处"%len(stub))
stub.sort(reverse=True)
for db,pb,k,m in stub[:80]:
    lines.append("   donor%-4d port%-3d %s :: %s"%(db,pb,k,m))

# 闭包：移植相关类引用但移植树里不存在的类型
lines.append("")
lines.append("## E. 断链（移植相关类里引用、但移植树中不存在的类型）")
ref=re.compile(r'L[\w/$]+;')
missing_types=collections.Counter()
for k in port_rel:
    try:
        txt=open(p[k]['f'],encoding='utf-8',errors='replace').read()
    except Exception: continue
    for t in set(ref.findall(txt)):
        if t not in p: missing_types[t]+=1
lines.append("断链类型数=%d"%len(missing_types))
for t,c in missing_types.most_common(40):
    lines.append("   %-70s 被%d个类引用"%(t,c))

open(OUT,'w',encoding='utf-8').write("\n".join(lines))
print("报告 ->",OUT)
print("\n".join(lines[:40]))