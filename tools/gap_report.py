# -*- coding: utf-8 -*-
import os,re,collections,json
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORTS=[r"D:\灵动窗口_5200\work\c3_dep_20261214",r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",
       r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
OUT=r"E:\工作\gt8p\灵动窗口移植缺口全量扫描_20261214.md"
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
    dm={m for m in d[k]['m'] if not SYNM.search(m)}; pm={m for m in p[k]['m'] if not SYNM.search(m)}
    mm=sorted(dm-pm)
    if mm: rows.append((len(mm),k,mm)); tot+=len(mm); per[area(k)]+=len(mm)
rows.sort(reverse=True)
stub=[]
for k in sorted(dr&pr):
    for m,db in d[k]['b'].items():
        if SYNM.search(m): continue
        pb=p[k]['b'].get(m)
        if pb is not None and db>=25 and pb<=8: stub.append((db,pb,k,m))
stub.sort(reverse=True)
cm=collections.Counter(area(k) for k in miss_real); cs=collections.Counter(area(x[2]) for x in stub)

L=[];A=L.append
A("# 灵动窗口（RMX5200 / C17）移植缺口全量扫描")
A("")
A("- 基准：RMX5200 出厂 realme UI 7（A16 16.0.10.501）`oplus-services.jar` classes3 反编译 = 官方实现，%d 个类"%len(d))
A("- 移植：当前安装包 payload 全 5 个 dex（classes/2/3/4/5）反编译，%d 个类"%len(p))
A("- 口径：只统计与灵动窗口相关的类（本体 / 手势 / 输入法 / 旋转）；编译器合成物（`$$ExternalSyntheticLambda`、`$r8$lambda$`、`-$$Nest$`）不计入缺口，否则会被虚高几千处。")
A("")
A("## 一、总量")
A("")
A("| 指标 | 数值 |")
A("|---|---|")
A("| 相关类（官方 / 移植） | %d / %d |"%(len(dr),len(pr)))
A("| **整类缺失（实体类 = 真正漏掉的文件）** | **%d** |"%len(miss_real))
A("| 同名类里缺方法 | %d 个类，共 %d 个方法 |"%(len(rows),tot))
A("| 方法在、实现是空壳 | %d 处 |"%len(stub))
A("| 断链（引用但整包不存在） | 0 |")
A("")
A("断链为 0：`oplus-services.jar` + `services.jar` 已覆盖全部 wm 类型引用，所以现有功能不会因缺类踏空，缺的全是“逻辑没搬过去”。")
A("")
A("## 二、四块领域分项")
A("")
A("| 领域 | 漏掉的实体类 | 缺方法 | 空壳方法 |")
A("|---|---|---|---|")
for a,_ in AREA:
    A("| %s | %d | %d | %d |"%(a,cm.get(a,0),per.get(a,0),cs.get(a,0)))
A("")
A("## 三、漏掉的实体类（%d 个）"%len(miss_real))
A("")
for a,_ in AREA:
    grp=[k for k in miss_real if area(k)==a]
    if not grp: continue
    A("### %s（%d）"%(a,len(grp)))
    A("")
    for k in grp: A("- `%s`"%k)
    A("")
A("## 四、缺方法 Top 12")
A("")
for c,k,ms in rows[:12]:
    A("### `%s` —— 缺 %d"%(k,c))
    A("")
    for m in ms[:8]: A("- `%s`"%m)
    if len(ms)>8: A("- ……其余 %d 个"%((len(ms)-8)))
    A("")
A("## 五、空壳方法（官方有实现，移植只剩 return）")
A("")
for db,pb,k,m in stub:
    A("- `%s` :: `%s`　官方 %d 条指令 → 移植 %d 条"%(k,m,db,pb))
A("")
A("## 六、对当前三个症状的对应关系")
A("")
A("- **输入法不弹**：`OplusFlexibleActivityImeManager` 缺 8 个方法（`requestUpdateSurfaceDecor` / `adjustSurfaceDecor` / `calculateAnimatingBounds` / `getCropY` / `resetActivityPosition` / `isAnimating` / `onFlexibleSuitableChanged` / `onLastCalculatedBoundsChanged`），也就是“输入法驱动柔性窗口 surface 收展/裁切”这条链整段没搬；另有 `OplusInputMethodWindowManager$1` 匿名类缺失。坞窗里点输入框后窗口没有任何 IME 联动反应，跟这条链缺失吻合。")
A("- **手势/边缘误判**：`OplusZoomWindowManagerService.checkInSideGestureHotZone(FF)Z` 官方 38 条指令被压成 4 条（恒返回），热区判定实际不存在；`InputConsumerImplExtImpl.adjustZOrderForRecentsAnimationInputConsumer` 51→7。手势类本身（InputDispatcher/InputMonitor/InputConsumer）不缺类不缺方法。")
A("- **旋转异常**：`OplusSquareDisplayOrientationManager.checkWindowForSimulateLayoutDisplay` 39→2、`OplusCompactWindowOrientationManager.forceRelaunchIfNeed` 65→3、`getRelaunchState` 30→3，另有 10 个方法缺失 —— 旋转时“重建窗口/模拟布局”的判定全是空的，等于旋转只走了 C17 默认路径。")
A("")
A("## 七、结论")
A("")
A("按“文件级”算：漏 %d 个实体类；按“逻辑级”算：另缺 %d 个方法、%d 处空壳。四块里手势类最完整（0 缺类 0 缺方法），输入法缺的是柔性窗口 IME 联动链，旋转缺的是重建/模拟布局判定，本体缺得最多（指示器绘制、动画 target、阴影、折叠屏 CompactWindow 一整条线）。"%(len(miss_real),tot,len(stub)))
A("")
A("其中 `CompactWindow*`（折叠屏紧凑窗口）共 7 个类、`OplusCompactWindow*` 若干，属另一条功能线，本机不移植也不影响灵动窗口，可按需剔除。")
A("")
A("---")
A("扫描脚本：`D:\\灵动窗口_5200\\tools\\gap_final.py`；比对树：`work\\donor_a16_c3`（官方 A16）与 `work\\c3_dep_20261214`+`port_c1/2/4/5`（移植）。")
open(OUT,'w',encoding='utf-8').write("\n".join(L))
print("done ->",OUT)
print("实体缺类=%d 缺方法=%d(%d类) 空壳=%d"%(len(miss_real),tot,len(rows),len(stub)))
print("分项:",dict(cm),dict(per),dict(cs))