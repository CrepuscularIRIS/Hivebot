#!/usr/bin/env python3
"""第 38 轮的重跑读数：从输出文件里取，文档里写的数都从这里来（不手抄）。"""
import json, re, statistics
from pathlib import Path

def soak(out_dir, soak_out):
    out = (Path(out_dir) / 'soak.out').read_text(encoding='utf-8', errors='replace')
    drv = (Path(out_dir) / 'driver.out').read_text(encoding='utf-8')
    d = json.loads((Path(soak_out) / 'soak.json').read_text(encoding='utf-8'))
    u = d['units_detail']
    normal = [x for x in u if x['kind'] == 'normal']
    f = sorted(x['fileMs'] / 1000 for x in normal)
    t = sorted(x['totalMs'] / 1000 for x in normal)
    g = lambda a: ('%g' % a)
    print('driver:', ' | '.join(drv.strip().splitlines()))
    m = re.search(r'汇总：(\d+) 个单元里 (\d+) 个通过；引擎启动 (\d+) 次；轮转 (\d+) 次；总耗时 ([\d.]+) 秒', out)
    print('units: %s 里 %s 通过；启动 %s 次；轮转 %s 次；总耗时 %s 秒' % m.groups())
    m = re.search(r'暖场：Chief ([\d.]+) 秒 回了 PONG', out); print('warmup:', m.group(1))
    print('normal n=%d file s: min %s max %s median %s； total s: min %s max %s median %s' % (
        len(normal), g(f[0]), g(f[-1]), g(statistics.median(f)), g(t[0]), g(t[-1]), g(statistics.median(t))))
    for l in out.splitlines():
        if re.search(r'正常退出 （单元|崩溃 （单元', l): print('interrupt:', l[:60])
        if re.search(r'（graceful-stop|（crash）', l): print('   ->', re.sub(r'^.*?(?=单元 \d+/20)', '', l)[:170])
        if '轮转第' in l and '没成' in l: print('rotation retry:', l[:70])
    m = re.search(r'^launcher=.*$', out, re.M); print('cleanup line:', m.group(0))
    print('注意 lines:', len([l for l in out.splitlines() if '注意' in l]))
    m = re.search(r'^RESULT: (\S+)', out, re.M); print('health:', m.group(1))
    print('final:', [l for l in out.splitlines() if l.startswith('SOAK RESULT') or l.startswith('fresh-boot=')])

if __name__ == '__main__':
    soak('/tmp/r38-run/rerun/soak', '/tmp/bot-r38-soak/soak-out')
