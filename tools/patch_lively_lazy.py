# -*- coding: utf-8 -*-
# 根因修复：灵动面板管理器原在 FloatHandleViewManager 构造期创建，systemReady 早期
# OplusLivelyFloatConfigHelper.initRusHelper()/registerReceiver 依赖未就绪，卡住 FC.init。
# 改为首次真正需要面板时创建（非定时/延迟兜底），构造期不再触碰这些依赖。
import io

WM = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(WM, encoding='utf-8').read()

def sub1(t, old, new, tag):
    assert t.count(old) == 1, '[%s]=%d' % (tag, t.count(old))
    return t.replace(old, new)

if 'mAtms:' in t:
    print('already patched')
    raise SystemExit

# 1) 增加 mAtms 字段
t = sub1(t, '.field private mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;\n',
         '.field private mAtms:Lcom/android/server/wm/ActivityTaskManagerService;\n\n.field private mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;\n',
         'atms-field')

# 2) 构造器：存 atms，去掉 boot 期创建
old_ctor = '''    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_lively_init_end

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    invoke-direct {v0, p1, p3, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V

    iput-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    :cond_lively_init_end
    return-void'''
new_ctor = '''    iput-object p3, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    return-void'''
t = sub1(t, old_ctor, new_ctor, 'ctor')

# 3) 新增 ensureLively
ensure = '''
.method private ensureLively()V
    .registers 5

    iget-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    if-eqz v0, :cond_end

    invoke-static {}, Lcom/android/server/wm/FlexibleWindowUtils;->isSupportLivelyUI()Z

    move-result v0

    if-eqz v0, :cond_end

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    iget-object v1, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mContext:Landroid/content/Context;

    iget-object v2, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    if-eqz v2, :cond_end

    invoke-direct {v0, v1, v2, p0}, Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;-><init>(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/floathandle/FloatHandleViewManager;)V

    iput-object v0, p0, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->mLivelyFloatHandleViewManager:Lcom/android/server/wm/floathandle/LivelyFloatHandleViewManager;

    :cond_end
    return-void
.end method
'''
t = t.rstrip('\n') + '\n' + ensure.strip('\n') + '\n'

# 4) 每个委托方法开头先 ensureLively
for name in ['notifyItemChanged', 'notifyItemMoved', 'notifyItemRemoved', 'notifyItemInserted',
             'scrollToPosition', 'hideLivelyPanel', 'screenTurnedOn', 'getLivelyRadius',
             'onFloatHandleViewSingleTapUp']:
    head = '.method public %s(' % name
    i = t.index(head)
    # 找到方法签名行后的第一个空行之后的位置插入
    j = t.index('\n', i) + 1
    # 跳过 .param 行与空行
    lines = []
    while True:
        j2 = t.index('\n', j) + 1
        seg = t[j:j2].strip()
        if seg == '' or seg.startswith('.param'):
            j = j2
            continue
        break
    t = t[:j] + '\n    invoke-direct {p0}, Lcom/android/server/wm/floathandle/FloatHandleViewManager;->ensureLively()V\n\n' + t[j:]

io.open(WM, 'w', encoding='utf-8', newline='\n').write(t)
print('patched lazy lively init')
