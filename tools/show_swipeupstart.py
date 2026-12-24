P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip()=='.method public onSwipeUPStart()V':
        for k in range(i,i+18):
            print("%d| %s"%(k+1,L[k]))
        break