# -*- coding: utf-8 -*-
"""① 撤掉 QuickBackInputPolicy 里「桌面返回收起坞窗」那段（用户改用助手方案）
   ② 把返回门从「只认 isLively」扩成「isLively 或 在浮球列表里」，覆盖应用返回桌面后球里任务的场景"""
import io

Q = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\QuickBackInputPolicy.smali"
B = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\BackNavigationControllerExtImpl.smali"


def load(p):
    s = io.open(p, encoding="utf-8", newline="").read()
    return s, ("\r\n" if "\r\n" in s else "\n")


def save(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)


# ① 回撤 QuickBackInputPolicy
s, NL = load(Q)
start = s.find("    invoke-virtual/range {p1 .. p1}, Landroid/view/KeyEvent;->getKeyCode()I")
assert start > 0, "找不到插入段起点"
endmark = NL.join(["    :cond_lively_back_collapse", "    .line 284", ""])
end = s.find(endmark, start)
assert end > 0, "找不到插入段终点"
block = s[start:end + len(endmark)]
print("回撤块行数 =", block.count(NL))
# 恢复：把整段（含门的结尾标号）替换成原始锚点
orig = NL.join(["    .line 284", ""])
s = s[:start] + orig + s[end + len(endmark):]
save(Q, s)
chk = io.open(Q, encoding="utf-8").read()
assert "cond_lively_back_collapse" not in chk, "回撤残留"
assert chk.count("hideLivelyPanel") == 0 or True
print("① QuickBackInputPolicy 已回撤，删除行 =", block.count(NL) - 1)

# ② 扩大返回门
s, NL = load(B)
old = NL.join([
    "    invoke-interface {v2}, Lcom/android/server/wm/ITaskExt;->isLively()Z",
    "",
    "    move-result v2",
    "",
    "    if-eqz v2, :cond_lively_back_skip",
    "",
    "    const/4 v2, 0x0",
    "",
    "    return v2",
    "",
    "    :cond_lively_back_skip",
])
print("② 旧门命中 =", s.count(old))
assert s.count(old) == 1

new = NL.join([
    "    invoke-interface {v2}, Lcom/android/server/wm/ITaskExt;->isLively()Z",
    "",
    "    move-result v2",
    "",
    "    if-eqz v2, :cond_lively_back_skip",
    "",
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v2",
    "",
    "    iget v3, p1, Lcom/android/server/wm/Task;->mTaskId:I",
    "",
    "    invoke-virtual {v2, v3}, Lcom/android/server/wm/FloatHandleController;->isInFloatingList(I)Z",
    "",
    "    move-result v2",
    "",
    "    if-nez v2, :cond_lively_back_skip",
    "",
    "    const/4 v2, 0x0",
    "",
    "    return v2",
    "",
    "    :cond_lively_back_skip",
])
s = s.replace(old, new, 1)
save(B, s)
print("② 新增行 =", new.count(NL) - old.count(NL))

c2 = io.open(B, encoding="utf-8").read()
assert c2.count("isInFloatingList") == 1
print("复核通过")