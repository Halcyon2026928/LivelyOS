# -*- coding: utf-8 -*-
import os,re,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORTS=[r"D:\灵动窗口_5200\work\c3_dep_20261214",r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",
       r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
OUT=r"E:\工作\gt8p\灵动窗口移植缺口全量扫描_20261214.md"
RAW=r"D:\灵动窗口_5200\work\gap_final.txt"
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
d=scan([DONOR]); p=scan(PORTS)
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
SYNC=re.compile(r'\$\$ExternalSyntheticLambda|\$\$Lambda\$')
SYNM=re.compile(r'\$\$ExternalSyntheticLambda|\$r8\$lambda\$|-\$\$Nest\$|^lambda\$|^access\$')
dr={k for k in d if area(k)}; pr={k for k in p if area(k)}
miss=sorted(dr-pr); miss_real=[k for k in miss if not SYNC.search(k)]
rows=[];tot=0;per=collections.Counter()
for k in sorted(dr&pr):
    dm={m for m in d[k]['m'] if not SYNM.search(m)}
    pm={m for m in p[k]['m'] if not SYNM.search(m)}
    mm=sorted(dm-pm)
    if mm: rows.append((len(mm),k,mm));tot+=len(mm);per[area(k)]+=len(mm)
rows.sort(reverse=True)
stub=[]
for k in sorted(dr&pr):
    for m,db in d[k]['b'].items():
        if SYNM.search(m): continue
        pb=p[k]['b'].get(m)
        if pb is not None and db>=25 and pb<=8: stub.append((db,pb,k,m))
stub.sort(reverse=True)
# 断链
ref=re.compile(r'Lcom/android/server/wm/[\w/$]+;')
mt=collections.Counter()
for k in pr:
    try: txt=open(p[k]['f'],encoding='utf-8',errors='replace').read()
    except Exception: continue
    for t in set(ref.findall(txt)):
        if t not in p: mt[t]+=1

L=[]
A=L.append
A("# 灵动窗口（5200）移植缺口全量扫描")
A("")
A("扫描时间：2026-12-14　|　对象：当前安装包 payload（oplus-services.jar 全 5 个 dex）")
A("")
A("基准：RMX5200 出厂 realme UI 7（A16 16.0.10.501）oplus-services.jar → classes3 反编译，即功能官方实现。")
A("移植：`D:\\灵动窗口_5200\\work\\c3_dep_20261214`（classes3）+ classes4/5 + classes1/2，共 %d 类，与官方 classes3 %d 类逐类逐方法比对。"%(len(p),len(d)))
A("口径：编译器合成产物（`$$ExternalSyntheticLambda`、`$r8$lambda$`、`-$$Nest$`）不计入“漏”，否则会被误算成几千处。")
A("")
A("## 总量")
A("")
A("| 指标 | 数值 |")
A("|---|---|")
A("| 相关类（官方） | %d |"%len(dr))
A("| 相关类（移植） | %d |"%len(pr))
A("| 整类缺失（含合成） | %d |"%len(miss))
A("| **整类缺失（实体类，即“漏的文件”）** | **%d** |"%len(miss_real))
A("| 同名类里缺方法 | %d 个类 / %d 个方法 |"%(len(rows),tot))
A("| 方法在但实现是空壳 | %d 处 |"%len(stub))
A("| 断链（引用了但整包没有的 wm 类型） | %d 个 |"%len(mt))
A("")
A("## 一、四块领域的分项")
A("")
A("| 领域 | 整类缺失 | 缺方法 | 空壳 |")
A("|---|---|---|---|")
cm=collections.Counter(area(k) for k in miss_real)
cs=collections.Counter(area(x[2]) for x in stub)
for a,_ in AREA:
    A("| %s | %d | %d | %d |"%(a,cm.get(a,0),per.get(a,0),cs.get(a,0)))
A("")
A("## 二、漏掉的实体类（%d 个）"%len(miss_real))
A("")
for a,_ in AREA:
    grp=[k for k in miss_real if area(k)==a]
    if not grp: continue
    A("### %s（%d）"%(a,len(grp)))
    A("")
    for k in grp: A("- `%s`"%k)
    A("")
A("## 三、缺方法最多的类（Top 15）")
A("")
for c,k,ms in rows[:15]:
    A("- `%s` 缺 %d"%(k,c))
    for m in ms[:6]: A("    - `%s`"%m)
    if len(ms)>6: A("    - ……其余 %d 个"%((len(ms)-6)))
A("")
A("## 四、空壳方法（官方有实现、移植只剩 return）")
A("")
for db,pb,k,m in stub:
    A("- `%s` :: `%s`（官方 %d 条指令 / 移植 %d 条）"%(k,m,db,pb))
A("")
A("## 五、断链（引用但整包没有的 wm 类型）")
A("")
if mt:
    for t,c in mt.most_common(40): A("- `%s`（%d 处引用）"%(t,c))
else:
    A("无。classes3/4/5 与 classes1/2 合起来已覆盖全部 wm 引用。")
A("")
open(OUT,'w',encoding='utf-8').write("\n".join(L))
open(RAW,'w',encoding='utf-8').write("\n".join(L))
print("相关类 官方%d 移植%d"%(len(dr),len(pr)))
print("整类缺失 %d(实体%d) / 缺方法类 %d 方法 %d / 空壳 %d / 断链 %d"%(len(miss),len(miss_real),len(rows),tot,len(stub),len(mt)))
print("四块：",dict(cm),dict(per),dict(cs))
print("断链示例：",mt.most_common(8))
print("写入:",OUT)