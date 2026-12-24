# -*- coding: utf-8 -*-
"""修 dispatchLivelyStateChange 的 NoSuchMethodError：
donor 的 Lambda5(Task;I)/Lambda6(Ctrl;Info;I)/Lambda11(Info;I) 在 C17 已被占用（签名不同），
改名为独立类，并补 donor 的 4 个合成方法。逻辑逐指令照 donor 搬，不改语义。"""
import io, os

W = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm"
C = os.path.join(W, "FloatHandleController.smali")
L_TASK = "Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState;"
L_POST = "Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;"
L_NOTI = "Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne;"

txt = io.open(C, encoding='utf-8').read()

# 1) 换掉 dispatchLivelyStateChange 中两处 lambda 引用（仅方法体范围内）
s = txt.index('.method public dispatchLivelyStateChange(')
e = txt.index('.end method', s)
body = txt[s:e]
old5 = "Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda5;"
old6 = "Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambda6;"
assert body.count(old5) == 2 and body.count(old6) == 2, (body.count(old5), body.count(old6))
body = body.replace(old5, L_TASK).replace(old6, L_POST)
txt = txt[:s] + body + txt[e:]

# 2) 追加 4 个合成方法（逐指令照 donor）
add = '''
.method static synthetic lambda$dispatchLivelyStateChange$31(Lcom/android/server/wm/Task;I)V
    .registers 5
    .param p0, "finalTask"    # Lcom/android/server/wm/Task;
    .param p1, "state"    # I

    .line 2260
    if-eqz p0, :cond_1c

    .line 2261
    invoke-virtual {p0}, Lcom/android/server/wm/Task;->getWrapper()Lcom/android/server/wm/ITaskWrapper;

    move-result-object v0

    invoke-interface {v0}, Lcom/android/server/wm/ITaskWrapper;->getExtImpl()Lcom/android/server/wm/ITaskExt;

    move-result-object v0

    check-cast v0, Lcom/android/server/wm/TaskExtImpl;

    .line 2262
    .local v0, "taskEx":Lcom/android/server/wm/TaskExtImpl;
    invoke-virtual {v0}, Lcom/android/server/wm/TaskExtImpl;->getFlexibleCaptionView()Lcom/android/server/wm/FlexibleCaptionView;

    move-result-object v1

    .line 2263
    .local v1, "captionView":Lcom/android/server/wm/FlexibleCaptionView;
    if-eqz v1, :cond_1c

    .line 2264
    const/4 v2, 0x2

    if-ne p1, v2, :cond_17

    const/4 v2, 0x0

    goto :goto_19

    :cond_17
    const/16 v2, 0x8

    :goto_19
    invoke-virtual {v1, v2}, Lcom/android/server/wm/FlexibleCaptionView;->setVisibility(I)V

    .line 2267
    .end local v0    # "taskEx":Lcom/android/server/wm/TaskExtImpl;
    .end local v1    # "captionView":Lcom/android/server/wm/FlexibleCaptionView;
    :cond_1c
    return-void
.end method

.method public static synthetic $r8$lambda$P6_ZJcoGvyeQ-03c2aryphT71IU(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V
    .registers 3

    invoke-direct {p0, p1, p2}, Lcom/android/server/wm/FloatHandleController;->lambda$dispatchLivelyStateChange$33(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V

    return-void
.end method

.method private synthetic lambda$dispatchLivelyStateChange$33(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V
    .registers 5
    .param p1, "info"    # Lcom/android/server/wm/floathandle/FloatHandleInfo;
    .param p2, "state"    # I

    .line 2270
    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyStateChangeListeners:Ljava/util/ArrayList;

    new-instance v1, {L_NOTI}

    invoke-direct {{v1, p1, p2}}, {L_NOTI}-><init>(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V

    invoke-virtual {v0, v1}, Ljava/util/ArrayList;->forEach(Ljava/util/function/Consumer;)V

    .line 2273
    return-void
.end method

.method static synthetic lambda$dispatchLivelyStateChange$32(Lcom/android/server/wm/floathandle/FloatHandleInfo;ILcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)V
    .registers 3
    .param p0, "info"    # Lcom/android/server/wm/floathandle/FloatHandleInfo;
    .param p1, "state"    # I
    .param p2, "listener"    # Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;

    .line 2271
    invoke-interface {p2, p0, p1}, Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;->onLivelyChanged(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V

    .line 2272
    return-void
.end method
'''
add = add.replace("LAMBDA_NOTI", L_NOTI).replace("LAMBDA_NOTI->", L_NOTI + "->")
# 上面 replace 顺序问题修正
add = add.replace(L_NOTI + "L_NOTI->", L_NOTI + "->")
assert 'LAMBDA_NOTI' not in add
io.open(C, 'w', encoding='utf-8', newline='\n').write(txt.rstrip('\n') + '\n' + add)

# 3) 三个 lambda 类（照 donor，改类名/引用）
def cls(name, iface, fields, ctor_sig, ctor_body, run_sig, run_body):
    return f'''.class public final synthetic Lcom/android/server/wm/{name};
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements {iface}


# instance fields
{fields}

# direct methods
.method public synthetic constructor <init>({ctor_sig})V
    .registers {ctor_body[0]}

    .line 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V

{ctor_body[1]}
    return-void
.end method


# virtual methods
{run_sig}
{run_body}
.end method
'''

task_state = cls(
    "FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState",
    "Ljava/lang/Runnable;",
    '''.field public final synthetic f$0:Lcom/android/server/wm/Task;

.field public final synthetic f$1:I
''',
    "Lcom/android/server/wm/Task;I",
    ("3", '''    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState;->f$0:Lcom/android/server/wm/Task;

    iput p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState;->f$1:I
'''),
    '''.method public final run()V
    .registers 3

    .line 0''',
    '''    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState;->f$0:Lcom/android/server/wm/Task;

    iget v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState;->f$1:I

    invoke-static {v0, v1}, Lcom/android/server/wm/FloatHandleController;->lambda$dispatchLivelyStateChange$31(Lcom/android/server/wm/Task;I)V

    return-void''')

post = cls(
    "FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch",
    "Ljava/lang/Runnable;",
    '''.field public final synthetic f$0:Lcom/android/server/wm/FloatHandleController;

.field public final synthetic f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

.field public final synthetic f$2:I
''',
    "Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;I",
    ("4", '''    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$0:Lcom/android/server/wm/FloatHandleController;

    iput-object p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iput p3, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$2:I
'''),
    '''.method public final run()V
    .registers 4

    .line 0''',
    '''    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$0:Lcom/android/server/wm/FloatHandleController;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$1:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iget v2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch;->f$2:I

    invoke-static {v0, v1, v2}, Lcom/android/server/wm/FloatHandleController;->$r8$lambda$P6_ZJcoGvyeQ-03c2aryphT71IU(Lcom/android/server/wm/FloatHandleController;Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V

    return-void''')

noti = cls(
    "FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne",
    "Ljava/util/function/Consumer;",
    '''.field public final synthetic f$0:Lcom/android/server/wm/floathandle/FloatHandleInfo;

.field public final synthetic f$1:I
''',
    "Lcom/android/server/wm/floathandle/FloatHandleInfo;I",
    ("3", '''    iput-object p1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne;->f$0:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iput p2, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne;->f$1:I
'''),
    '''.method public final accept(Ljava/lang/Object;)V
    .registers 4

    .line 0''',
    '''    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne;->f$0:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    iget v1, p0, Lcom/android/server/wm/FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne;->f$1:I

    check-cast p1, Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;

    invoke-static {v0, v1, p1}, Lcom/android/server/wm/FloatHandleController;->lambda$dispatchLivelyStateChange$32(Lcom/android/server/wm/floathandle/FloatHandleInfo;ILcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)V

    return-void''')

for name, body in [
    ("FloatHandleController$$ExternalSyntheticLambdaLivelyTaskState", task_state),
    ("FloatHandleController$$ExternalSyntheticLambdaLivelyPostDispatch", post),
    ("FloatHandleController$$ExternalSyntheticLambdaLivelyNotifyOne", noti)]:
    io.open(os.path.join(W, name + ".smali"), 'w', encoding='utf-8', newline='\n').write(body)
    print("wrote", name)

print("FloatHandleController.smali: 修改引用 2 处 / 新增方法 4 个（+行数见编译后行数差）")
