# -*- coding: utf-8 -*-
import os,re,sys,json,collections
DONOR=r"D:\灵动窗口_5200\work\donor_a16_c3"
C3   =r"D:\灵动窗口_5200\work\c3_dep_20261214"
OTHER=[r"D:\灵动窗口_5200\work\port_c4",r"D:\灵动窗口_5200\work\port_c5",r"D:\灵动窗口_5200\work\port_c1",r"D:\灵动窗口_5200\work\port_c2"]
CLS=re.compile(r'^\.class\s+.*?(L[^;]+;)\s*$')
SELFREF=re.compile(r'(L[\w/$]+;)->([\w<>$0-9]+)(:\(?|\()')
BAD=re.compile(r'\$\$ExternalSyntheticLambda|\$r8\$lambda\$|-\$\$Nest\$')
AREA=[('手势拦截',r'^(InputDispatcher|InputMonitor|InputConsumer|Gesture|GlobalDragAndDrop)'),
      ('输入法',r'(Ime|InputMethod|SoftInput|Keyboard)'),
      ('横竖屏旋转',r'(Orientation|Rotation|SquareDisplay|BracketMode|PocketStudio)'),
      ('灵动窗口本体',r'^(Flexible|FloatHandle|Lively|Zoom|OplusZoom|Putt|Caption|OplusFlexible|OplusCompactWindow|CompactWindow)')]
def area(c):
    n=c.lstrip('L').split('/')[-1]
    for a,rx in AREA:
        if re.search(rx,n): return a
    return None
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
def parse(p):
    L=open(p,encoding='utf-8',errors='replace').read().split('\n')
    fields={};methods={};cur=None;buf=[];head=[]
    i=0
    while i<len(L):
        s=L[i].strip()
        if cur is None and s.startswith('.method'):
            sig=s[7:].strip(); buf=[L[i]]; cur=sig
        elif cur is not None:
            buf.append(L[i])
            if s=='.end method':
                key=sig.split(' ',1)[-1].replace(' ','')
                methods.setdefault(key,len(methods)); methods[key]=None
                methods[key]=('\n'.join(buf),sig)
                cur=None;buf=[]
        elif s.startswith('.field'):
            t=s.split(':',1)[1].split('=')[0].strip() if ':' in s else s
            nm=s.split(':',1)[0].split()[-1]
            fields[nm+':'+t]=L[i]
        i+=1
    return methods,fields
def mkey(sig):
    return sig.split(' ',1)[-1].replace(' ','')
def selfrefs(block):
    fs=set();ms=set()
    for m in re.finditer(r'(L[\w/$]+;)->([\w<>$0-9]+)(:|=\()', block):
        cls,nm,kind=m.group(1),m.group(2),m.group(3)
        yield cls,nm,kind,block[m.start():m.start()+160]

dn=idx(DONOR); c3=idx(C3)
uni=dict(c3)
for r in OTHER:
    for k,v in idx(r).items(): uni.setdefault(k,v)
mode=sys.argv[1] if len(sys.argv)>1 else 'dry'
print("donor %d / c3 %d / 全宇宙 %d"%(len(dn),len(c3),len(uni)))
# ---- Phase1: 缺失整类（含传递依赖）
seed=[c for c in dn if area(c) and c not in uni and not re.search(r'\$r8\$',c)]
copy=set()
queue=list(seed)
while queue:
    c=queue.pop()
    if c in copy or c in uni or c not in dn: continue
    copy.add(c)
    txt=open(dn[c],encoding='utf-8',errors='replace').read()
    for t in set(re.findall(r'Lcom/android/server/wm/[\w/$]+;',txt)):
        if t not in uni and t not in copy and t in dn: queue.append(t)
print("Phase1 待搬整类: %d（种子 %d）"%(len(copy),len(seed)))
# ---- Phase2: 方法回填
plan=[];skipped=[];addlines=0
for c in sorted(dn):
    if not area(c) or c not in uni: continue
    dm,fdd=parse(dn[c]); pm,fd=parse(uni[c])
    missing=[k for k in dm if k not in pm]
    if not missing: continue
    # 依赖闭包：自身方法可能调用自身缺失方法/字段
    want=set(missing); changed=True
    while changed:
        changed=False
        for k in list(want):
            block=dm[k][0]
            for cl,nm,kind,_ in selfrefs(block):
                if cl!=c: continue
                if kind==':' :
                    key=nm  # 已在 selfrefs 里丢了类型，用前缀匹配
                else:
                    mk=nm
                    if not any(x.split('(')[0]==mk for x in want|set(pm)):
                        # 需要同名的 donor 方法
                        cand=[x for x in dm if x.split('(')[0]==mk]
                        for x in cand:
                            if x not in want: want.add(x); changed=True
    # 检查外部 wm 依赖
    ok=[];bad=[]
    for k in sorted(want,key=lambda x:(x.split('(')[0],x)):
        block=dm[k][0]
        extmiss=[t for t in set(re.findall(r'Lcom/android/server/wm/[\w/$]+;',block)) if t not in uni and t not in copy and t!=c]
        if extmiss: bad.append((k,extmiss))
        else: ok.append(k)
    if ok:
        add=sum(dm[k][0].count('\n')+1 for k in ok); addlines+=add
        plan.append((area(c),c,len(ok),add,[k.split('(')[0] for k in ok][:6]))
    if bad: skipped.append((c,bad))
print("Phase2 回填类: %d, 方法 %d, 行数 %d"%(len(plan),sum(x[2] for x in plan),addlines))
print("Phase2 跳过(外部缺类): %d 类"%(len(skipped)))
for a,c,n,ad,s in sorted(plan,key=lambda x:-x[2])[:15]: print("  %-6s %-52s +%d 方法 %d行  %s"%(a,c.split('/')[-1],n,ad,",".join(s)))
json.dump({"copy":sorted(copy),"plan":[[x[1],x[2]] for x in plan]},open(r"D:\灵动窗口_5200\work\splice_plan2.json","w"))