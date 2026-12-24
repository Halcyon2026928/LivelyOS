# -*- coding: utf-8 -*-
"""
屏蔽灵动窗口「屏外窗口被限 1 帧」的两处压帧下发：
1) classes4  LivelyViewFpsPolicy.setAppFpsLow(String)  —— 原实现经 oplus_vrr_service
   setFrameRateTargetControl(1.0f, pkg) 把灵动应用整体压到 1fps（官方 lively 省电策略），
   这里整段停发，避免卡片/球里的视频被限到 1 帧。
2) classes3  FlexibleTaskPerformanceManager.setAppFpsForFlexibleTask —— 对 lively 任务
   直接跳过 WMS 侧压帧（与 3820 上验证过的做法一致，只影响 lively，不动别的窗口）。
自动适配 CRLF / LF。
"""
import io

C3 = r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskPerformanceManager.smali"
C4L = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyViewFpsPolicy.smali"


def load(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        s = f.read()
    return s, ("\r\n" if "\r\n" in s else "\n")


def save(p, s):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


# ---------- classes3 ----------
src3, NL = load(C3)
print("classes3 换行 =", repr(NL))

anchor3 = NL.join([
    "    :cond_d",
    "    iget-object v0, p0, Lcom/android/server/wm/FlexibleTaskPerformanceManager;->mDefaultInputMethod:Ljava/lang/String;",
    "",
])
print("c3 锚点命中 =", src3.count(anchor3))
assert src3.count(anchor3) == 1, "classes3 锚点不唯一"

gate_lines = [
    "    :cond_d",
    "    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;",
    "",
    "    move-result-object v0",
    "",
    "    iget v2, p1, Lcom/android/server/wm/Task;->mTaskId:I",
    "",
    "    invoke-virtual {v0, v2}, Lcom/android/server/wm/FloatHandleController;->isLively(I)Z",
    "",
    "    move-result v0",
    "",
    "    if-nez v0, :cond_lively_fps_gate",
    "",
    "    return-void",
    "",
    "    :cond_lively_fps_gate",
    "    iget-object v0, p0, Lcom/android/server/wm/FlexibleTaskPerformanceManager;->mDefaultInputMethod:Ljava/lang/String;",
    "",
]
gate3 = NL.join(gate_lines)
src3 = src3.replace(anchor3, gate3, 1)
save(C3, src3)
print("classes3 新增行 =", len(gate_lines) - 3, "删除行 = 0")

# ---------- classes4 ----------
src4, NL4 = load(C4L)
print("classes4 换行 =", repr(NL4))

marker = ".method setAppFpsLow(Ljava/lang/String;)V"
i = src4.find(marker)
assert i > 0, "classes4 未找到 setAppFpsLow"
endtok = NL4 + ".end method"
j = src4.find(endtok, i)
assert j > 0, "classes4 未找到方法结束"
old_body = src4[i:j + len(endtok)]
print("classes4 原方法行数 =", old_body.count(NL4))

new_lines = [
    ".method setAppFpsLow(Ljava/lang/String;)V",
    "    .registers 2",
    "    .param p1, \"pkg\"    # Ljava/lang/String;",
    "",
    "    .line 132",
    "    return-void",
    ".end method",
]
new_body = NL4.join(new_lines)
src4 = src4[:i] + new_body + src4[j + len(endtok):]
save(C4L, src4)
print("classes4 删除行 =", old_body.count(NL4), "新增行 =", len(new_lines) - 1)

# ---------- 复核 ----------
t3 = io.open(C3, encoding="utf-8").read()
assert t3.count("cond_lively_fps_gate") == 2, "classes3 门未闭合"
t4 = io.open(C4L, encoding="utf-8").read()
assert "setFrameRateTargetControl" in t4, "restoreAppFps 的 FRTC 调用应保留"
assert t4.count(".method setAppFpsLow") == 1
print("复核通过：classes3 门 2 处、classes4 setAppFpsLow 已停发、restoreAppFps 保留")