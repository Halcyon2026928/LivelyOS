import io
p = 'work/c17_smali3/com/android/server/wm/FlexibleWindowUtils.smali'
t = io.open(p, encoding='utf-8').read()
assert 'isSupportLivelyUI()Z' not in t, 'already patched'
m = '''
.method public static isSupportLivelyUI()Z
    .registers 1

    const/4 v0, 0x1

    return v0
.end method
'''
t = t.rstrip('\n') + '\n' + m.strip('\n') + '\n'
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('FlexibleWindowUtils +5 lines')
