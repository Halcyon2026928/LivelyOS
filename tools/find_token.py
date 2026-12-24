# -*- coding: utf-8 -*-
import glob, os

TARGETS = [
    "Lcom/coui/appcompat/poplist/PopupListItem$Builder;",
    "Lcom/android/wm/shell/R$drawable;",
    "Lcom/android/wm/shell/R$string;",
    "flexible_mini_icon",
    "flexible_mini_run_icon",
    "setIconId",
    "setIcon",
]
for t in TARGETS:
    print("==", t)
    for d in ("work/sysui_c17_dex", "work/sysui_donor_dex"):
        hit = []
        for f in sorted(glob.glob(d + "/*.dex")):
            if t.encode() in open(f, "rb").read():
                hit.append(os.path.basename(f))
        print("   ", d, hit)
