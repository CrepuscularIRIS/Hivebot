#!/usr/bin/env python3
"""把这一轮的原始记录收进 m17。每个文件按严格的 UTF-8 读一遍；读不了的原样不收，列出来由 README 说明。
用法：file-m17.py <证据目录> <名字>=<来源目录> …   来源目录里收 summary.txt、run.out、driver.out、out/*.txt（不收 .log）"""
import os, shutil, sys
DST = sys.argv[1]
bad = []
def copy(src, dst):
    try:
        open(src, 'rb').read().decode('utf-8')
    except UnicodeDecodeError as e:
        bad.append('%s（%s）' % (os.path.relpath(src, os.path.dirname(src.rstrip('/'))), str(e)[:60]))
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
for spec in sys.argv[2:]:
    name, src = spec.split('=', 1)
    for f in ('summary.txt', 'run.out', 'driver.out'):
        if os.path.exists(os.path.join(src, f)):
            copy(os.path.join(src, f), os.path.join(DST, name, f))
    out = os.path.join(src, 'out')
    if os.path.isdir(out):
        for f in sorted(os.listdir(out)):
            if f.endswith('.txt'):
                copy(os.path.join(out, f), os.path.join(DST, name, 'out', f))
n = sum(len(fs) for _, _, fs in os.walk(DST))
print('收进', DST, '共', n, '个文件；不是合法 UTF-8、没收的：', bad or '无')
