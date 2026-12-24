# -*- coding: utf-8 -*-
import re,collections
exec(open(r"D:\灵动窗口_5200\tools\portmissing.py",encoding="utf-8").read().split("rounds=0")[0])
port=scan(PORT); donor=scan(DONOR)
print("port",len(port),"donor",len(donor))
t='Lcom/android/server/wm/floathandle/FloatHandleViewManager;'
print("in port:",t in port,"in donor:",t in donor)
if t in donor:
    print("donor createView keys:",[k for k in donor[t][5] if 'createView' in k])
    print("port createView keys:",[k for k in port[t][5] if 'createView' in k])
    print("chain_has:",chain_has(port,t,'createView()Lcom/android/server/wm/floathandle/FloatHandleView;'))