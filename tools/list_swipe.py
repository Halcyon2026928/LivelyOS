# -*- coding: utf-8 -*-
import os
D=r"D:\灵动窗口_5200\work\donor_a16_c3"; P=r"D:\灵动窗口_5200\work\c3_dep_20261214"
for root,lab in ((D,'官方'),(P,'C17')):
    print("="*20,lab,"含 Swipe 的方法")
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'): continue
            for l in open(os.path.join(dp,f),encoding='utf-8',errors='replace').read().split('\n'):
                s=l.strip()
                if s.startswith('.method') and 'Swipe' in s and 'lambda' not in s:
                    print("   %-44s %s"%(f,s[7:100]))