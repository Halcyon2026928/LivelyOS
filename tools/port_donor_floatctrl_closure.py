# -*- coding: utf-8 -*-
"""把 donor 的 lambda/合成方法补齐到 classes3 的 FloatHandleController。
classes4 的 lively 类是 donor 汇编产物，运行时按 donor 签名调用宿主方法；
C17 版编号不同，因此把所有被引用的 donor 方法 + donor lambda 类搬入，
lambda 类统一改名为 LambdaD<N> 规避与 C17 同名类冲突。逻辑逐指令照 donor。"""
import io, os, re, sys

D = r"C:\Temp\lv5200sep\donor_op3\com\android\server\wm\FloatHandleController.smali"
W = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
O = os.path.join(W, "FloatHandleController.smali")
DB = os.path.dirname(D)
LAM_RE = r'Lcom/android/server/wm/FloatHandleController\$\$ExternalSyntheticLambda(\d+);'

dl = io.open(D, encoding='utf-8').read().splitlines()
dms, raw = {}, {}
i = 0
while i < len(dl):
    if dl[i].startswith('.method'):
        m = re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', dl[i])
        if m:
            j = i
            while '.end method' not in dl[j]:
                j += 1
            k = (m.group(1), m.group(2), m.group(3))
            dms[k] = dl[i:j + 1]
            raw[k] = "\n".join(dl[i:j + 1])
        i = j + 1
    else:
        i += 1

ot = io.open(O, encoding='utf-8').read()
om = set()
for l in ot.splitlines():
    if l.startswith('.method'):
        m = re.search(r'([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s]+)', l)
        if m:
            om.add((m.group(1), m.group(2), m.group(3)))

seeds = [
    ('$r8$lambda$42WDDezwbN9Mc1ZA1sMgA_QeleQ', 'Lcom/android/server/wm/FloatHandleController;', 'V'),
    ('$r8$lambda$6i2kPsxOszHCtDjNIf3mGWJ6Zy0', 'Lcom/android/server/wm/FloatHandleController;ILcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$Bg_HjJeCZGW4F_cSI_f_gQ4_WnE', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$E7beyyUgEIsFumLXq2AOya0uxa4', 'Lcom/android/server/wm/FloatHandleController;', 'V'),
    ('$r8$lambda$ImGwd50Ya9vgTrhdR8d9xnpqcv0', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;II', 'V'),
    ('$r8$lambda$Jn9Ix4f8C9fnbZGYytzOsvRQzXA', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;', 'V'),
    ('$r8$lambda$KZYUyoyzmBYC2iLE6ugOqxSJ3lQ', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$N28dkJe835StWYjh4FmXPUW227s', 'Lcom/android/server/wm/FloatHandleController;', 'V'),
    ('$r8$lambda$VfpMbT7WKnI0bZqu1LF64kfYGcA', 'Lcom/android/server/wm/FloatHandleController;ZLcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$aocE8zMnBlWVHXOGGy27fO9vLRM', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$cWBaYoSIVcNXllT4lDbz5b2ArMw', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;Landroid/graphics/Rect;Landroid/graphics/Rect;Lcom/android/server/wm/Task;', 'V'),
    ('$r8$lambda$hnHv_vGlBYd6Xm3FKztyR2tUw54', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/Task;', 'V'),
    ('$r8$lambda$jsQgDEIsZssK9WLqFGFTfnRTFas', 'Lcom/android/server/wm/FloatHandleController;', 'V'),
    ('$r8$lambda$yEVK95OACYo4hDpsOfuntlbjVmE', 'Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('$r8$lambda$yGAcf4eVVE74aLaosHGHygT1FVY', 'Lcom/android/server/wm/FloatHandleController;ILcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('lambda$needSetFps$42', 'Ljava/lang/String;Ljava/util/concurrent/atomic/AtomicBoolean;ILcom/android/server/wm/Task;', 'Z'),
    ('lambda$onFloatOpenAnimationStartInner$23', 'Lcom/android/server/wm/Task;Landroid/graphics/Rect;', 'V'),
    ('lambda$removeFloatHandleInner$7', 'ILcom/android/server/wm/floathandle/FloatHandleInfo;', 'Z'),
    ('lambda$startLastIconRemoveAnimation$21', 'FILandroid/graphics/Rect;Landroid/view/SurfaceControl$Transaction;Landroid/view/SurfaceControl;Landroid/animation/ValueAnimator;', 'V'),
    ('lambda$updateFocusToNextApp$41', 'Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/Task;', 'V'),
    ('startFloatOpenStaticToFlexibleAnim', 'Landroid/graphics/Rect;Landroid/graphics/Rect;Lcom/android/server/wm/Task;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
    ('startFloatToFullScreenAnimation', 'Landroid/graphics/Rect;Landroid/graphics/Rect;Lcom/android/server/wm/Task;Lcom/android/server/wm/floathandle/FloatHandleInfo;', 'V'),
]

methods_todo = {s for s in seeds if s not in om}
lambda_todo = set()

def scan_lambda(text):
    return {int(x) for x in re.findall(LAM_RE, text)}

changed = True
while changed:
    changed = False
    for k in list(methods_todo):
        body = raw[k]
        for mm in re.finditer(r'Lcom/android/server/wm/FloatHandleController;->([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s,\n]+)', body):
            kk = (mm.group(1), mm.group(2), mm.group(3))
            if kk in om or kk in methods_todo:
                continue
            if kk in dms:
                methods_todo.add(kk); changed = True
            else:
                print("  !! self ref not in donor:", kk)
        for n in scan_lambda(body):
            if n not in lambda_todo:
                lambda_todo.add(n); changed = True
    for n in list(lambda_todo):
        p = os.path.join(DB, f"FloatHandleController$$ExternalSyntheticLambda{n}.smali")
        if not os.path.exists(p):
            print("  !! donor lambda file missing:", n); continue
        txt = io.open(p, encoding='utf-8').read()
        for mm in re.finditer(r'Lcom/android/server/wm/FloatHandleController;->([A-Za-z0-9_$<>]+)\(([^)]*)\)([^\s,\n]+)', txt):
            kk = (mm.group(1), mm.group(2), mm.group(3))
            if kk in om or kk in methods_todo: continue
            if kk in dms:
                methods_todo.add(kk); changed = True
            else:
                print("  !! lambda self ref not in donor:", kk)
        for n2 in scan_lambda(txt):
            if n2 not in lambda_todo:
                lambda_todo.add(n2); changed = True

print("methods:", len(methods_todo), "lambdas:", sorted(lambda_todo))

def rewrite(text):
    return re.sub(r'Lcom/android/server/wm/FloatHandleController\$\$ExternalSyntheticLambda(\d+);',
                  r'Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaD\1;', text)
def rewrite_self(text, n):
    text = text.replace(f'FloatHandleController$$ExternalSyntheticLambda{n};', f'FloatHandleController$$ExternalSyntheticLambdaD{n};')
    text = text.replace(f'FloatHandleController$$ExternalSyntheticLambda{n}\n', f'FloatHandleController$$ExternalSyntheticLambdaD{n}\n')
    return text

# 1) 追加方法
add = []
for k in sorted(methods_todo):
    add.append(rewrite(raw[k]))
assert 'FloatHandleController$$ExternalSyntheticLambdaD' in "\n".join(add)
io.open(O, 'w', encoding='utf-8', newline='\n').write(ot.rstrip('\n') + '\n\n' + "\n\n".join(add) + '\n')

# 2) 新增 lambda 类
for n in sorted(lambda_todo):
    p = os.path.join(DB, f"FloatHandleController$$ExternalSyntheticLambda{n}.smali")
    txt = io.open(p, encoding='utf-8').read()
    txt = re.sub(r'FloatHandleController\$\$ExternalSyntheticLambda(\d+)(?=[;\s])',
                 r'FloatHandleController$$ExternalSyntheticLambdaD\1', txt)
    out = os.path.join(W, f"FloatHandleController$$ExternalSyntheticLambdaD{n}.smali")
    io.open(out, 'w', encoding='utf-8', newline='\n').write(txt)
print("wrote lambda classes:", len(lambda_todo))
