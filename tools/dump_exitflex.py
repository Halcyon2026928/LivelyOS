D=r"D:\灵动窗口_5200\work\donor_a16_c3\com\android\server\wm\FlexibleTaskController.smali"
L=open(D,encoding='utf-8',errors='replace').read().split('\n')
for i,l in enumerate(L):
    if l.strip().startswith('.method') and 'public exitFlexibleTask(Lcom/android/server/wm/Task;ZIIZZ)V' in l:
        print("%d| %s"%(i+1,l.strip()))
        j=i
        while j<len(L) and L[j].strip()!='.end method':
            t=L[j].strip()
            if t.startswith(('invoke-','const-string','if-',':cond',':goto','goto','return','new-instance','iget')):
                print("  %d| %s"%(j+1,t[:125]))
            j+=1
        print("  --- 共 %d 行"%(j-i+1)); break