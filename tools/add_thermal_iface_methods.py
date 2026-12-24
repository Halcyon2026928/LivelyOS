# -*- coding: utf-8 -*-
"""给 classes4 的 LivelyViewFpsPolicy$1 补 C17 接口新增的两个抽象方法，
实现照 framework.jar 的 IThermalStatusListener$Default 空体（官方默认语义）。"""
import io

p = r"D:\灵动窗口_5200\work\smali4_cur\com\android\server\wm\floathandle\LivelyViewFpsPolicy$1.smali"
t = io.open(p, encoding='utf-8').read()
assert 'notifyAmbientThermal' not in t and 'notifyMultiPotsThermal' not in t

add = '''
.method public notifyAmbientThermal(I)V
    .registers 2
    .param p1, "temp"    # I
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Landroid/os/RemoteException;
        }
    .end annotation

    .line 34
    return-void
.end method

.method public notifyMultiPotsThermal(I[I[I)V
    .registers 4
    .param p1, "size"    # I
    .param p2, "levels"    # [I
    .param p3, "temps"    # [I
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Landroid/os/RemoteException;
        }
    .end annotation

    .line 43
    return-void
.end method
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(t.rstrip('\n') + '\n' + add)
print("LivelyViewFpsPolicy$1.smali: 新增 2 个方法（约 +28 行），删除 0 行")
