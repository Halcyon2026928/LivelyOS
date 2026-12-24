P=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\PanoramaFoldWorkBranchController.smali"
L=open(P,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'startToMiniWhenMultiFlexible' in l:
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            t=L[j].strip()
            if t.startswith(('invoke-','const-string','if-',':cond',':goto','goto','return','move-result','sget','iget')):
                print("%d| %s"%(j+1,t[:130]))
            j+=1
        break