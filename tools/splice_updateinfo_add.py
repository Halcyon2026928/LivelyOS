# -*- coding: utf-8 -*-
"""把官方 C17 的 updateInfoMapForAdd 三分支结构搬回 5200 移植版，
并把官方 3 个 ExternalSyntheticLambda 换成移植版已有的实例 lambda 4/5/6。"""
import io

OFF = r'D:\灵动窗口_5200\work\official5200_c3\smali\com\android\server\wm\FloatHandleController.smali'
PORT = r'D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali'


def read_lines(path):
    with io.open(path, encoding='utf-8', newline='') as f:
        data = f.read()
    nl = '\r\n' if '\r\n' in data else '\n'
    return data.split(nl), nl


off, nl = read_lines(OFF)
print('newline:', repr(nl))


def find_method(lines, sig):
    start = None
    for i, line in enumerate(lines):
        if line.startswith('.method ') and sig in line:
            start = i
            break
    assert start is not None, sig
    for j in range(start, len(lines)):
        if lines[j].startswith('.end method'):
            return start, j
    raise AssertionError('no end')


s, e = find_method(off, 'updateInfoMapForAdd(')
body = off[s:e + 1]
print('official method lines:', len(body), 'registers:', body[1].strip())

REPL = {
    '29': '    invoke-direct {p0, p1}, Lcom/android/server/wm/FloatHandleController;->lambda$updateInfoMapForAdd$4(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V',
    '30': '    invoke-direct {p0, v5}, Lcom/android/server/wm/FloatHandleController;->lambda$updateInfoMapForAdd$5(Lcom/android/server/wm/floathandle/FloatHandleInfo;)V',
    '31': '    invoke-direct {p0, v3, p1}, Lcom/android/server/wm/FloatHandleController;->lambda$updateInfoMapForAdd$6(ILcom/android/server/wm/floathandle/FloatHandleInfo;)V',
}

out = []
i = 0
done = set()
while i < len(body):
    line = body[i]
    hit = None
    if 'new-instance' in line and 'ExternalSyntheticLambda' in line:
        for name in REPL:
            if 'Lambda' + name + ';' in line:
                hit = name
                break
    if hit is None:
        out.append(line)
        i += 1
        continue
    # 结构：new-instance / <空行> / invoke-direct <init> / <空行> / invoke-virtual post
    span = body[i:i + 5]
    assert 'invoke-direct' in span[2] and '<init>' in span[2], span
    assert 'invoke-virtual' in span[4] and 'post(Ljava/lang/Runnable;)Z' in span[4], span
    out.append(REPL[hit])
    done.add(hit)
    i += 5

assert done == set(REPL.keys()), done
assert not any('ExternalSyntheticLambda' in l for l in out)

port, pnl = read_lines(PORT)
ps, pe = find_method(port, 'updateInfoMapForAdd(')
print('ported method lines:', pe - ps + 1, 'new:', len(out), 'delta:', len(out) - (pe - ps + 1))
new_lines = port[:ps] + out + port[pe + 1:]
with io.open(PORT, 'w', encoding='utf-8', newline='') as f:
    f.write(pnl.join(new_lines))
print('written, new total lines:', len(new_lines))
