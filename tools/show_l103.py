P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'lambda$onSwipeUPStart$103' in l:
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            print("%d| %s"%(j+1,L[j])); j+=1
        break