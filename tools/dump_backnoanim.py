D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FloatHandleController.smali"
L=open(D,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'exitFlexibleTaskWindowToBackWithNoAnim' in l:
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            print("%d| %s"%(j+1,L[j].rstrip())); j+=1
        break