#!/usr/bin/env python3
'''和 mk17b.py 一样抽某一遍的读数表，给没有 driver.out 的那一遍用：起止取自 run.out。
用法：mk17c.py <名字> <那一遍的目录> <目录在 README 里的名字>   → /tmp/r32-run/m17-<名字>-table.md'''
import contextlib, importlib.util, io, sys
name, run, label = sys.argv[1], sys.argv[2], sys.argv[3]
spec = importlib.util.spec_from_file_location('mk17', '/tmp/r32-run/mk17.py')
m = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(m)
m.MISS.clear()
rows, files, out = m.steps(run)
body = ['| 步骤 | 结果 | 起止 | 记录 |', '|---|---|---|---|']
for r in rows:
    res = m.reading(run, r['name'])
    mark = '' if r['ok'] else ('**不一致**（rc=%s，期望 %s）：' % (r['rc'], r['want']))
    body.append('| %s | %s%s | %s–%s | `%s/out/%s.txt` |' % (r['name'], mark, res.replace(chr(164), chr(96)), r['start'], r['end'], label, r['name']))
t = m.rd(run + '/run.out')
a0 = m.one(r'accept start (\d\d:\d\d:\d\d)', t, 'run.out accept start')
b0 = m.one(r'accept rc=(\d+) (\d\d:\d\d:\d\d)', t, 'run.out accept rc')
last = m.last_lines(run)
open('/tmp/r32-run/m17-%s-table.md' % name, 'w', encoding='utf-8').write(chr(10).join(body) + chr(10))
print('起', a0 and a0.group(1), '跑完', b0 and b0.group(1), b0 and b0.group(2), '（取自 run.out；这一遍没有 driver.out）')
print('第一步起', rows[0]['start'], '最后一步止', rows[-1]['end'])
print(chr(10).join(last))
print(chr(10).join(body))
print('没抽到:', sorted(set(m.MISS)) or '无')
