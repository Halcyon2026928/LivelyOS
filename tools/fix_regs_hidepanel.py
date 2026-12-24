# -*- coding: utf-8 -*-
"""修 hideLivelyPanel 寄存器：.registers 6 下 p0==v4，被日志字符串覆盖导致 VerifyError。"""
import os
import shutil

ROOT = r'D:\灵动窗口_5200\work\c17_smali3'
BAK = r'E:\灵动坞OS\版本备份\5200模块\源码_球显隐_第四轮_改前_20261212'
MGR = os.path.join(ROOT, r'com\android\server\wm\floathandle\FloatHandleViewManager.smali')


def rd(p):
    with open(p, 'rb') as f:
        return f.read().decode('utf-8')


def wr(p, s):
    with open(p, 'wb') as f:
        f.write(s.encode('utf-8'))


s = rd(MGR)

old = ('.method public hideLivelyPanel()V\n'
       '    .registers 6\n')
new = ('.method public hideLivelyPanel()V\n'
       '    .registers 8\n')
assert s.count(old) == 1, ('anchor', s.count(old))
os.makedirs(BAK, exist_ok=True)
shutil.copy2(MGR, os.path.join(BAK, os.path.basename(MGR)))
s = s.replace(old, new)
wr(MGR, s)

# 打印方法体供人工核对
start = s.index('.method public hideLivelyPanel()V')
end = s.index('.end method', start) + len('.end method')
print(s[start:end])
