import io
p = 'work/c17_smali3/com/android/server/wm/floathandle/FloatHandleViewManager.smali'
t = io.open(p, encoding='utf-8').read()
t = t.replace('.method public onLiveLyViewRemoved(Z)V\n    .registers 1',
              '.method public onLiveLyViewRemoved(Z)V\n    .registers 2')
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
