# -*- coding: utf-8 -*-
import os,re,collections,json
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
PORTS=[r"D:\灵动窗口_5200\work\c3_dep_20261214",r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",
       r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
def scan(roots):
    data={}
    for root in roots:
        for dp,_,fs in os.walk(root):
            for f in fs:
                if not f.endswith('.smali'):continue
                cls=None
                for ln in open(os.path.join(dp,f),encoding='utf-8',errors='replace'):
                    st=ln.strip()
                    if cls is None:
                        m=CLS.match(st)
                        if m: cls=m.group(1); break
                if cls: data[cls]=os.path.join(dp,f)
    return data
d=scan([DONOR]); p=scan(PORTS)
print("donor classes3=%d  port(all dex)=%d"%(len(d),len(p)))
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow|Splitscreen|Split)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
SYN=re.compile(r'\$\$ExternalSyntheticLambda|\$\$Lambda\$')
dr={k for k in d if area(k)}; pr={k for k in p if area(k)}
miss=sorted(dr-pr); miss_real=[k for k in miss if not SYN.search(k)]
print("相关类 官方=%d 移植=%d  整类缺失=%d(实体%d)"%(len(dr),len(pr),len(miss),len(miss_real)))
cnt=collections.Counter(area(k) for k in miss_real)
for a,_ in AREA: print("   %-8s %-4d"%(a,cnt.get(a,0)))
print()
print("实体缺失清单：")
for k in miss_real: print("   [%s] %s"%(area(k),k))