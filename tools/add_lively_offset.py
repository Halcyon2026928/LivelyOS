# -*- coding: utf-8 -*-
p=r"D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FlexibleTaskController.smali"
src=open(p,encoding='utf-8').read()
lines=src.split('\n')
# 定位四参方法
start=None
for i,l in enumerate(lines):
    s=l.strip()
    if s.startswith('.method private relayoutFlexibleTaskWhenDisplayChanged') and 'FlexibleTaskLayoutResult;' in s.replace(' ',''):
        start=i; break
assert start is not None, "未找到四参方法"
end=start
while lines[end].strip()!='.end method': end+=1
# 方法内找 setLaunchBounds 前的插入点
ins=None
for i in range(start,end):
    if 'Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;' in lines[i]:
        for j in range(i+1,min(i+6,end)):
            if 'FlexibleTaskInfo;->setLaunchBounds(Landroid/graphics/Rect;)V' in lines[j]:
                ins=i; break
    if ins is not None: break
assert ins is not None, "未找到插入点"
# 回退到该条 iget 之前的 .line 行
k=ins-1
while lines[k].strip()=='' : k-=1
if lines[k].strip().startswith('.line'): ins=k
block='''    .line 7040
    invoke-static {}, Lcom/android/server/wm/OplusZoomSettingsObserver;->getInstance()Lcom/android/server/wm/OplusZoomSettingsObserver;

    move-result-object v5

    invoke-virtual {v5}, Lcom/android/server/wm/OplusZoomSettingsObserver;->isLivelySupportAndEnable()Z

    move-result v5

    if-eqz v5, :cond_lively_skip

    invoke-static {}, Lcom/android/server/wm/FloatHandleController;->getInstance()Lcom/android/server/wm/FloatHandleController;

    move-result-object v5

    iget v6, v3, Lcom/android/server/wm/Task;->mTaskId:I

    invoke-virtual {v5, v6}, Lcom/android/server/wm/FloatHandleController;->isLively(I)Z

    move-result v5

    if-eqz v5, :cond_lively_skip

    .line 7041
    iget-object v5, v14, Lcom/android/server/wm/floathandle/FloatHandleInfo;->flexibleTaskInfo:Lcom/android/server/wm/FlexibleTaskInfo;

    new-instance v6, Landroid/graphics/Rect;

    invoke-direct {v6, v11}, Landroid/graphics/Rect;-><init>(Landroid/graphics/Rect;)V

    invoke-virtual {v5, v6}, Lcom/android/server/wm/FlexibleTaskInfo;->setOriginLaunchBounds(Landroid/graphics/Rect;)V

    .line 7042
    const/16 v5, 0xfa0

    const/4 v6, 0x0

    invoke-virtual {v11, v5, v6}, Landroid/graphics/Rect;->offset(II)V

    :cond_lively_skip
'''.split('\n')
new=lines[:ins]+(block if block[-1]!='' else block[:-1])+lines[ins:]
open(p,'w',encoding='utf-8',newline='\n').write('\n'.join(new))
print("插入点方法内偏移: 第 %d 行(方法起始 %d)"%(ins+1,start+1))
print("新增 %d 行 / 删除 0 行"%(len(block if block[-1]!='' else block[:-1])))