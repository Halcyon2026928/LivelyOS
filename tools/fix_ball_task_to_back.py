# -*- coding: utf-8 -*-
"""① 回撤返回门里的 isInFloatingList 扩展（第2点，实测无效）
   ② 入球那一刻把球内任务压到栈底（官方 Task.moveToBack），让 positionChildTaskAt 永远选不到球内任务"""
import io

B = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\BackNavigationControllerExtImpl.smali"
F = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali"


def load(p):
    s = io.open(p, encoding="utf-8", newline="").read()
    return s, ("\r\n" if "\r\n" in s else "\n")


def save(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)


# ---------- ① 回撤扩门 ----------
s, NL = load(B)
ext = NL.join([
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v2",
    "",
    "    move-object/from16 v4, p1",
    "",
    "    iget v3, v4, Lcom/android/server/wm/Task;->mTaskId:I",
    "",
    "    invoke-virtual {v2, v3}, Lcom/android/server/wm/FloatHandleController;->isInFloatingList(I)Z",
    "",
    "    move-result v2",
    "",
    "    if-nez v2, :cond_lively_back_skip",
    "",
])
print("① 扩门块命中:", s.count(ext))
assert s.count(ext) == 1
s = s.replace(ext, "", 1)
save(B, s)
c = io.open(B, encoding="utf-8").read()
assert "isInFloatingList" not in c, "回撤残留"
print("① 已删除扩门 12 行，返回门回到只认 isLively 的原样")

# ---------- ② 入球压栈底 ----------
INSERT = [
    "    if-eqz p1, :cond_lively_mtb_skip",
    "",
    "    iget-object v8, p0, Lcom/android/server/wm/FloatHandleController;->mAtms:Lcom/android/server/wm/ActivityTaskManagerService;",
    "",
    "    if-eqz v8, :cond_lively_mtb_skip",
    "",
    "    iget-object v8, v8, Lcom/android/server/wm/ActivityTaskManagerService;->mRootWindowContainer:Lcom/android/server/wm/RootWindowContainer;",
    "",
    "    if-eqz v8, :cond_lively_mtb_skip",
    "",
    "    iget v9, p1, Lcom/android/server/wm/floathandle/FloatHandleInfo;->taskId:I",
    "",
    "    const/4 v10, 0x2",
    "",
    "    invoke-virtual {v8, v9, v10}, Lcom/android/server/wm/RootWindowContainer;->anyTaskForId(II)Lcom/android/server/wm/Task;",
    "",
    "    move-result-object v8",
    "",
    "    if-eqz v8, :cond_lively_mtb_skip",
    "",
    "    const-string v9, \"lively\"",
    "",
    "    const/4 v10, 0x0",
    "",
    "    invoke-virtual {v8, v9, v10}, Lcom/android/server/wm/Task;->moveToBack(Ljava/lang/String;Lcom/android/server/wm/Task;)V",
    "",
    "    :cond_lively_mtb_skip",
]


def reg_sub(lines, mapping):
    out = []
    for ln in lines:
        for k, v in mapping.items():
            ln = ln.replace(k, v)
        out.append(ln)
    return out


s, NL = load(F)
total = 0
for sig, mapping in [
    (".method public addFloatHandle(Lcom/android/server/wm/floathandle/FloatHandleInfo;I)V",
     {"v8": "v8", "v9": "v9", "v10": "v10"}),
    (".method public addFloatHandle(Lcom/android/server/wm/floathandle/FloatHandleInfo;IZ)V",
     {"v8": "v1", "v9": "v2", "v10": "v3"}),
]:
    idx = s.find(sig)
    assert idx > 0, "找不到方法 " + sig
    # 找参数块结束（第一个 .line）
    p = s.find(NL + "    .line ", idx)
    assert p > 0
    body = NL.join([""] + reg_sub(INSERT, mapping) + [""])
    s = s[:p] + NL + NL.join(reg_sub(INSERT, mapping)) + s[p:]
    total += 1
    print("② 已插入:", sig.split("(")[1][:60], "行数 =", len(INSERT) - INSERT.count(""))

save(F, s)
c = io.open(F, encoding="utf-8").read()
print("校验 moveToBack 出现:", c.count("moveToBack(Ljava/lang/String;Lcom/android/server/wm/Task;)V"))
print("校验标号出现:", c.count("cond_lively_mtb_skip"))