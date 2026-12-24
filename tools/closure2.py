# -*- coding: utf-8 -*-
import json,os,re,collections
idx=json.load(open(r"D:\灵动窗口_5200\work\cls_index.json"))
universe=set(idx["opc"])|set(idx["svc"])
PORT=r"D:\灵动窗口_5200\work\c3_dep_20261214"
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
ref=re.compile(r'Lcom/android/server/wm/[\w/$]+;')
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
mt=collections.Counter(); where=collections.defaultdict(set)
for dp,_,fs in os.walk(PORT):
    for f in fs:
        if not f.endswith('.smali'): continue
        p=os.path.join(dp,f)
        cls=None
        txt=open(p,encoding='utf-8',errors='replace').read()
        m=CLS.match(txt.split('\n',1)[0].strip()) or CLS.search(txt[:200])
        if not m: continue
        cls=m.group(1)
        if not area(cls): continue
        for t in set(ref.findall(txt)):
            if t not in universe:
                mt[t]+=1; where[t].add(area(cls))
print("真实断链类型 %d"%len(mt))
for t,c in mt.most_common(50):
    print("  %s  (%d处, 领域:%s)"%(t,c,"/".join(sorted(x for x in where[t] if x))))