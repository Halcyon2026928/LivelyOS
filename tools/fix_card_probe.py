# -*- coding: utf-8 -*-
"""在 classes4 的 surfaceChanged 里插探针：打印 task SurfaceControl 与 SurfaceView 的 SurfaceControl。
只加日志，不改逻辑；临时寄存器用本方法内空闲的 v13/v14/v15（后续分支会重赋值，不影响）。"""
import io

P = r'D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyFloatHandleView$LivelyFloatHandleRecyclerViewAdapter$4.smali'
s = io.open(P, 'r', encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
orig = len(s.split(nl))

TAG = 'v15'
SB = 'v13'
TMP = 'v14'


def probe(parts, desc):
    """parts: ('r','v4') 追加对象; ('a','" txt"') 追加字符串字面量。"""
    body = [
        '    const-string %s, "LivelyPort"' % TAG,
        '    new-instance %s, Ljava/lang/StringBuilder;' % SB,
        '    invoke-direct {%s}, Ljava/lang/StringBuilder;-><init>()V' % SB,
        '    const-string %s, "%s"' % (TMP, desc),
        '    invoke-virtual {%s, %s}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;' % (SB, TMP),
        '    move-result-object %s' % SB,
    ]
    for kind, val in parts:
        if kind == 'a':
            body += [
                '    const-string %s, %s' % (TMP, val),
                '    invoke-virtual {%s, %s}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;' % (SB, TMP),
                '    move-result-object %s' % SB,
            ]
        else:
            body += [
                '    invoke-virtual {%s, %s}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;' % (SB, val),
                '    move-result-object %s' % SB,
            ]
    body += [
        '    invoke-virtual {%s}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;' % SB,
        '    move-result-object %s' % SB,
        '    invoke-static {%s, %s}, Landroid/util/Slog;->d(Ljava/lang/String;Ljava/lang/String;)I' % (TAG, SB),
    ]
    return nl.join(body)


anchor = ('    invoke-virtual {v2}, Lcom/android/server/wm/floathandle/LivelyFloatHandleView$MySurfaceView;->getSurfaceControl()Landroid/view/SurfaceControl;'
          + nl + nl + '    move-result-object v2' + nl)
assert s.count(anchor) == 1, 'svSC anchor count=%d' % s.count(anchor)
s = s.replace(anchor, anchor + nl + probe([('r', 'v4'), ('a', '" sv="'), ('r', 'v2')], 'SV tsc=') + nl, 1)

ap = ('    invoke-virtual {v0}, Landroid/view/SurfaceControl$Transaction;->apply()V' + nl
      + nl + '    goto :goto_1bc' + nl)
assert s.count(ap) == 1, 'apply anchor count=%d' % s.count(ap)
s = s.replace(ap,
              '    invoke-virtual {v0}, Landroid/view/SurfaceControl$Transaction;->apply()V' + nl
              + nl + probe([], 'SV applied') + nl + '    goto :goto_1bc' + nl, 1)

io.open(P, 'w', encoding='utf-8', newline='').write(s)
new = len(s.split(nl))
print('lines: %d -> %d (+%d)' % (orig, new, new - orig))
