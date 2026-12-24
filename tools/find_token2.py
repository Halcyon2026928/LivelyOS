# -*- coding: utf-8 -*-
import glob, os

TARGETS = [
    "Lcom/coui/appcompat/poplist/COUIIsolatedPopupListWindow;",
    "Lcom/coui/appcompat/poplist/COUIPopupListWindow;",
    "Lcom/coui/appcompat/poplist/PopupListItem;",
    "mDoMenuAnimation",
]
for t in TARGETS:
    print("==", t)
    for d in ("work/sysui_c17_dex", "work/sysui_donor_dex"):
        hit = [os.path.basename(f) for f in sorted(glob.glob(d + "/*.dex")) if t.encode() in open(f, "rb").read()]
        print("   ", d, hit)
