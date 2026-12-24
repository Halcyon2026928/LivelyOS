# -*- coding: utf-8 -*-
"""把 classes3 中签名与 C17 原生不一致的 FloatHandleController$$ExternalSyntheticLambda<N>
引用迁到 LambdaD<N>（内容照 donor 逐指令复制），并递归补齐它们依赖的 host 合成方法。
规则：主文件只替换“签名不匹配”的引用；D 副本内部一律 D 化（donor 编号与 C17 无关）。"""
import io, os, re, glob

W = r"D:\灵动窗口_5200\work\c17_smali3"
LW = os.path.join(W, "com", "android", "server", "wm")
HOST = os.path.join(LW, "FloatHandleController.smali")
DB = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm"
DONOR_HOST = os.path.join(DB, "FloatHandleController.smali")

def load(p):
    return io.open(p, encoding='utf-8').read()

def ctor_sigs(text):
    return set(re.findall(r'constructor <init>\(([^)]*)\)V', text))

loc = {}
for f in glob.glob(os.path.join(LW, "FloatHandleController$$ExternalSyntheticLambda*.smali")):
    mf = re.search(r'Lambda(D?\d+)\.smali$', f)
    if not mf:
        continue
    loc[mf.group(1)] = ctor_sigs(load(f))

REF = re.compile(r'FloatHandleController\$\$ExternalSyntheticLambda(\d+);-><init>\(([^)]*)\)V')
LAMTYPE = re.compile(r'FloatHandleController\$\$ExternalSyntheticLambda(\d+);')
NEWINS = re.compile(r'new-instance\s+v(\d+),\s+Lcom/android/server/wm/FloatHandleController\$\$ExternalSyntheticLambda(\d+);')

# ---- 1) 主文件：逐行找出需 D 化的行（new-instance + invoke-direct 成对）
lines = load(HOST).splitlines()
dset = set()
skip_lines = set()
i = 0
while i < len(lines):
    m = NEWINS.search(lines[i])
    if m:
        reg, num = m.group(1), m.group(2)
        # 向后找同寄存器的 invoke-direct
        j = i + 1
        while j < len(lines) and j < i + 20:
            mm = re.search(r'invoke-direct(?:/range)?\s+\{v' + reg + r'[^}]*\},\s+Lcom/android/server/wm/FloatHandleController\$\$ExternalSyntheticLambda(\d+);-><init>\(([^)]*)\)V', lines[j])
            if mm:
                n, sig = mm.group(1), mm.group(2)
                assert n == num, (i + 1, n, num)
                if sig not in loc.get(n, set()):
                    dset.add(n)
                    skip_lines.add(i); skip_lines.add(j)
                    lines[i] = lines[i].replace(f'ExternalSyntheticLambda{num};', f'ExternalSyntheticLambdaD{num};')
                    lines[j] = lines[j].replace(f'ExternalSyntheticLambda{num};', f'ExternalSyntheticLambdaD{num};')
                break
            j += 1
    i += 1
print("直接 D 化:", sorted(dset))

# ---- 2) 递归：生成 D 副本，D 副本内部全部 D 化，并收集 host 方法依赖
host_text = load(DONOR_HOST)
donor_ms, donor_raw = {}, {}
dl = host_text.splitlines()
k = 0
while k < len(dl):
    if dl[k].startswith('.method'):
        mm = re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', dl[k])
        if mm:
            e = k
            while '.end method' not in dl[e]:
                e += 1
            key = (mm.group(1), mm.group(2), mm.group(3))
            donor_raw[key] = "\n".join(dl[k:e + 1])
        k = e + 1
    else:
        k += 1

def host_methods(text):
    """本地 host 已有的方法签名集合（含刚追加的）"""
    return {(m.group(1), m.group(2), m.group(3))
            for l in text.splitlines() if l.startswith('.method')
            for m in [re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', l)] if m}

while True:
    cur = "\n".join(lines)
    have = host_methods(cur)
    todo_lams = set(dset)
    missing_ms = set()
    queue = list(dset)
    seen = set()
    while queue:
        n = queue.pop()
        if n in seen:
            continue
        seen.add(n)
        p = os.path.join(DB, f"FloatHandleController$$ExternalSyntheticLambda{n}.smali")
        if not os.path.exists(p):
            print("  !! donor lambda missing:", n); continue
        t = load(p)
        for mm in LAMTYPE.finditer(t):
            m2 = mm.group(1)
            if m2 not in todo_lams:
                todo_lams.add(m2); queue.append(m2)
        for mm in re.finditer(r'Lcom/android/server/wm/FloatHandleController;->([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s,\n]+)', t):
            key = (mm.group(1), mm.group(2), mm.group(3))
            if key not in have:
                if key in donor_raw:
                    missing_ms.add(key)
                else:
                    print("  !! donor method missing:", key)
    if not missing_ms:
        dset = todo_lams
        break
    # 追加缺失 host 方法（其内部 lambda 引用同样 D 化）
    add = []
    for key in sorted(missing_ms):
        body = donor_raw[key]
        body = LAMTYPE.sub(lambda m: f'FloatHandleController$$ExternalSyntheticLambdaD{m.group(1)};', body)
        for mm in LAMTYPE.finditer(donor_raw[key]):
            if mm.group(1) not in todo_lams:
                todo_lams.add(mm.group(1))
        add.append(body)
    lines.extend([""] + add)
    cur = "\n".join(lines)
    have = host_methods(cur)
    print("  追加 host 方法:", len(missing_ms), " 新 D 集合:", sorted(todo_lams))
    dset = todo_lams
    # 重新校验主文件中残留的不匹配引用（新追加方法已 D 化，无需处理）

# ---- 3) 写回主文件
io.open(HOST, 'w', encoding='utf-8', newline='\n').write("\n".join(lines) + "\n")

# ---- 4) 生成所有 D 副本
made = []
for n in sorted(dset):
    p = os.path.join(DB, f"FloatHandleController$$ExternalSyntheticLambda{n}.smali")
    if not os.path.exists(p):
        continue
    t = load(p)
    t = LAMTYPE.sub(lambda m: f'FloatHandleController$$ExternalSyntheticLambdaD{m.group(1)};', t)
    io.open(os.path.join(LW, f"FloatHandleController$$ExternalSyntheticLambdaD{n}.smali"), 'w',
            encoding='utf-8', newline='\n').write(t)
    made.append(n)
print("D 副本:", made)
