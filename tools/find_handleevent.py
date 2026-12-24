# -*- utf-8 -*-
import io, re, glob, os

root = r'work\c17_smali3\com\android\server\wm'
# 1) handleEvent 定义
p = os.path.join(root, 'FlexibleTaskController.smali')
lines = io.open(p, encoding='utf-8').read().splitlines()
for i, l in enumerate(lines):
    if re.match(r'\.method.*\bhandleEvent\b', l):
        print('handleEvent def at', i, ':', l)
        for l2 in lines[i:i + 30]:
            print('   ', l2)
        break

# 2) exitTo 常量
print('\n=== EXIT_TO fields ===')
for f in glob.glob(os.path.join(root, '*.smali')):
    try:
        t = io.open(f, encoding='utf-8').read()
    except Exception:
        continue
    for m in re.finditer(r'\.field [^\n]*\bEXIT_TO[A-Z_]*:I = (0x[0-9a-f]+)', t):
        print(os.path.basename(f), m.group(0))
