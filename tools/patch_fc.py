# -*- coding: utf-8 -*-
"""把 donor FloatHandleController 的 Lively 方法/字段/初始化补丁打进 C17 smali。"""
import json
import re
import sys

DONOR = r"D:\灵动窗口_5200\work\donor_fc\com\android\server\wm\FloatHandleController.smali"
TARGET = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"
CLOSURE = r"D:\灵动窗口_5200\work\fc_closure.json"
OUT = r"D:\灵动窗口_5200\work\c17_smali3\com\android\server\wm\FloatHandleController.smali"
CLS = "Lcom/android/server/wm/FloatHandleController;"

METHOD_RE = re.compile(r"^\.method (.+)$")
FIELDS = [
    '.field private mLivelyNotificationHelper:Lcom/android/server/wm/floathandle/LivelyNotificationHelper;',
    '.field private volatile mLivelyOpenRect:Ljava/util/concurrent/ConcurrentHashMap;',
    '.field private mLivelyStateChangeListeners:Ljava/util/ArrayList;',
    '.field private mLivelyViewFpsPolicy:Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;',
    '.field private mLivelyViewMemoryCpuPolicy:Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;',
    '.field private mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;',
]

INIT_FIELDS = """
.method private flexwinInitLivelyFields()V
    .registers 2

    new-instance v0, Ljava/util/concurrent/ConcurrentHashMap;

    invoke-direct {v0}, Ljava/util/concurrent/ConcurrentHashMap;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyOpenRect:Ljava/util/concurrent/ConcurrentHashMap;

    const/4 v0, 0x0

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mPendingFloatHandleInfo:Lcom/android/server/wm/floathandle/FloatHandleInfo;

    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyStateChangeListeners:Ljava/util/ArrayList;

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    invoke-direct {v0}, Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;-><init>()V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewMemoryCpuPolicy:Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    return-void
.end method
"""

INIT_LIVELY = """
.method private flexwinInitLively()V
    .registers 6

    :try_start_fw
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v0

    if-eqz v0, :fw_end

    invoke-virtual {v0}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupport()Z

    move-result v0

    if-eqz v0, :fw_end

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    invoke-direct {v0, v1}, Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;-><init>(Landroid/content/Context;)V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewFpsPolicy:Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewMemoryCpuPolicy:Lcom/android/server/wm/floathandle/LivelyViewMemoryCpuPolicy;

    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyViewFpsPolicy:Lcom/android/server/wm/floathandle/LivelyViewFpsPolicy;

    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    invoke-static {}, Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;->getInstance()Lcom/android/server/wm/floathandle/LivelyDefaultStatePolicy;

    move-result-object v0

    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    if-eqz v2, :cond_fw_end

    new-instance v0, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;

    iget-object v1, p0, Lcom/android/server/wm/FloatHandleController;->mContext:Landroid/content/Context;

    iget-object v2, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;

    iget-object v2, v2, Lcom/android/server/wm/ActivityTaskManagerService;->mWindowManager:Lcom/android/server/wm/WindowManagerService;

    invoke-direct {v0, v1, v2}, Lcom/android/server/wm/floathandle/LivelyNotificationHelper;-><init>(Landroid/content/Context;Lcom/android/server/wm/WindowManagerService;)V

    iput-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyNotificationHelper:Lcom/android/server/wm/floathandle/LivelyNotificationHelper;

    iget-object v0, p0, Lcom/android/server/wm/FloatHandleController;->mLivelyNotificationHelper:Lcom/android/server/wm/floathandle/LivelyNotificationHelper;

    invoke-virtual {p0, v0}, Lcom/android/server/wm/FloatHandleController;->registerLivelyStateChange(Lcom/android/server/wm/FloatHandleController$ILivelyStateChangeListener;)Z

    :cond_fw_end
    const-string v0, "FlexWin"

    const-string v1, "FloatHandleController.flexwinInitLively: bootstrap done"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    :fw_end
    :try_end_fw
    .catch Ljava/lang/Exception; {:try_start_fw .. :try_end_fw} :catch_fw

    return-void

    :catch_fw
    move-exception v0

    const-string v1, "FlexWin"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "FloatHandleController.flexwinInitLively: ERROR "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v1, v3}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    return-void
.end method
"""


def parse_methods(lines):
    """返回 [(header_full, start, end, name, sig, block_lines)]"""
    out = []
    i = 0
    n = len(lines)
    while i < n:
        m = METHOD_RE.match(lines[i])
        if m:
            start = i
            sig = m.group(1).strip()
            j = i + 1
            while j < n and not lines[j].startswith(".end method"):
                j += 1
            block = lines[start : j + 1]
            # 拆 name 与 (sig)
            head = sig.split(" ", 1)[-1]
            name, rest = head.split("(", 1)
            name = name.strip()
            if name.startswith("constructor "):
                name = name[len("constructor "):].strip()
            out.append((start, j, name, "(" + rest, block))
            i = j + 1
            continue
        i += 1
    return out


def main():
    donor = open(DONOR, encoding="utf-8").read().split("\n")
    tgt = open(TARGET, encoding="utf-8").read().split("\n")
    chosen = json.load(open(CLOSURE, encoding="utf-8"))["chosen"]

    dmap = {}
    for start, end, name, sig, block in parse_methods(donor):
        dmap[(name, sig)] = block
    tmap = {(n, s): (a, b) for a, b, n, s, _ in parse_methods(tgt)}

    missing_keys = []
    blocks = []
    skipped = []
    for key in chosen:
        name, sig = key.split(":", 1)
        name = name.strip()
        if (name, sig) in tmap:
            skipped.append(key)
            continue
        if (name, sig) not in dmap:
            missing_keys.append(key)
            continue
        blocks.append("\n".join(dmap[(name, sig)]))

    print("chosen=%d appended=%d skipped_existing=%d unresolved=%d" % (len(chosen), len(blocks), len(skipped), len(missing_keys)))
    for k in skipped:
        print("  skip(exists):", k)
    for k in missing_keys:
        print("  MISSING in donor:", k)
    if missing_keys:
        sys.exit(2)

    # 1) 字段：插到 .method static constructor <clinit> 之前
    clinit_idx = next(i for i, l in enumerate(tgt) if l.startswith(".method static constructor <clinit>"))
    tgt[clinit_idx:clinit_idx] = FIELDS + [""]

    # 2) 在 <init>(Context) 与 init(...) 的 return-void 前插调用
    def insert_call(lines, method_key, call_line):
        methods = parse_methods(lines)
        for start, end, name, sig, block in methods:
            if (name, sig) != method_key:
                continue
            last_ret = None
            for k in range(end - 1, start, -1):
                if lines[k].strip() == "return-void":
                    last_ret = k
            if last_ret is None:
                raise SystemExit("no return-void in %s" % (method_key,))
            lines[last_ret:last_ret] = ["", "    " + call_line, ""]
            return True
        raise SystemExit("method not found: %s" % (method_key,))

    insert_call(tgt, ("<init>", "(Landroid/content/Context;)V"),
                "invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->flexwinInitLivelyFields()V")
    insert_call(tgt, ("init", "(Landroid/content/Context;Lcom/android/server/wm/ActivityTaskManagerService;Lcom/android/server/wm/FlexibleTaskController;)V"),
                "invoke-virtual {p0}, Lcom/android/server/wm/FloatHandleController;->flexwinInitLively()V")

    # 3) 追加方法与初始化方法
    tgt = tgt + INIT_FIELDS.strip("\n").split("\n") + INIT_LIVELY.strip("\n").split("\n") 
    for b in blocks:
        tgt += b.split("\n")
    tgt.append("")

    open(OUT, "w", encoding="utf-8").write("\n".join(tgt))
    print("写回:", OUT, "行数", len(tgt))


if __name__ == "__main__":
    main()
