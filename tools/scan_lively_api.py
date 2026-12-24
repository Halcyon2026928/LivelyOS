# -*- coding: utf-8 -*-
# 统计 lively 关键接口在两侧树里的定义与调用次数
import os, io, sys

API = [
    'addLivelyOpenRect', 'removeLivelyOpenRect', 'getLivelyOpenRect',
    'getLivelyLeash', 'setLivelyLeash', 'getLivelySnapShot', 'setLivelySnapShot',
    'isLivelyToFullScreen', 'onExchangeFinishTransition', 'hideLivelyPanel',
    'isLively', 'isFlexibleTaskLivelyMaximizing', 'setFullTaskChangingToMini',
    'setFlexibleTaskLivelyMaximizing', 'isStaticToLively', 'updateFocusToNextApp',
]

def scan(root):
    stat = {k: {'def': 0, 'call': 0, 'files': set()} for k in API}
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if not fn.endswith('.smali'):
                continue
            p = os.path.join(dp, fn)
            with io.open(p, 'r', encoding='utf-8', errors='ignore') as fh:
                txt = fh.read()
            if 'Lively' not in txt and 'isLively' not in txt:
                continue
            lines = txt.split('\n')
            for l in lines:
                for k in API:
                    if k + '(' in l:
                        if l.startswith('.method'):
                            stat[k]['def'] += 1
                        elif 'invoke' in l:
                            stat[k]['call'] += 1
                            stat[k]['files'].add(os.path.relpath(p, root))
    return stat

a = scan(r'D:\灵动窗口_5200\work\donor_a16_c3')
b = scan(r'D:\灵动窗口_5200\work\c3_dep_20261214')
print('%-34s %8s %8s %8s %8s' % ('api', '官方def', '官方call', '移植def', '移植call'))
for k in API:
    print('%-34s %8d %8d %8d %8d' % (k, a[k]['def'], a[k]['call'], b[k]['def'], b[k]['call']))
print()
print('== 官方调用 removeLivelyOpenRect/addLivelyOpenRect 的文件 ==')
for k in ('removeLivelyOpenRect', 'addLivelyOpenRect', 'getLivelyLeash', 'getLivelySnapShot', 'onExchangeFinishTransition'):
    print(k, '->', sorted(a[k]['files']))
    print('   移植 ->', sorted(b[k]['files']))