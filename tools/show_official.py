# -*- utf-8 -*-
import io, re
p = r'D:\gt8p\decompiledOplusServices5200\sources\com\android\server\wm\FloatHandleController.java'
lines = io.open(p, encoding='utf-8', errors='replace').read().splitlines()

def show(pat, before=1, after=20, label=None):
    for i, ln in enumerate(lines):
        if re.search(pat, ln):
            print('=== %s @ %d' % (label or pat, i + 1))
            for j in range(max(0, i - before), min(len(lines), i + after)):
                print(lines[j])
            print()

show(r'void lambda\$updateInfoMapForAdd\$4\(')
show(r'void lambda\$updateInfoMapForAdd\$5\(')
show(r'void lambda\$updateInfoMapForAdd\$6\(')
show(r'public int getLivelySize\(')
show(r'public List<FloatHandleInfo> getLivelyList\(')
show(r'public int getLimitMaxFloatNum\(')
show(r'void dispatchLivelyStateChange\(')
