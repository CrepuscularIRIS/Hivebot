#!/usr/bin/env python3
"""K-060 的证据：把故障注入那个 home 里 Chief 和 worker 两段会话的关键事件列出来（只取 turn/start、turn/end、user/message、assistant/message；
user/message 只留来源和前 170 个字，assistant/message 只留前 150 个字）。时刻是本机时间（America/New_York）。
用法：extract.py <隔离 home> <输出文件>。只读；要 python 的 zstandard。"""
import glob
import json
import os
import sys
from datetime import datetime

import zstandard as zstd

home, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(home, '.ds-bot', 'sessions', '*', 'session-*', 'session.v4.jsonl.zstd')), key=os.path.getmtime)


def ts(tm):
    return datetime.fromtimestamp(tm / 1000).strftime('%H:%M:%S.%f')[:-3] if isinstance(tm, (int, float)) else str(tm)


with open(out, 'w', encoding='utf-8') as w:
    w.write('home: %s\n' % home)
    for f in files:
        w.write('== 会话 %s（文件最后写入 %s，%d 字节）\n' % (f.split('/session-')[1][:8], datetime.fromtimestamp(os.path.getmtime(f)).strftime('%H:%M:%S'), os.path.getsize(f)))
        with open(f, 'rb') as fh:
            text = zstd.ZstdDecompressor().stream_reader(fh).read().decode('utf-8', 'replace')
        for line in text.splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ty = d.get('type', '')
            data = d.get('data') or {}
            if ty not in ('turn/start', 'turn/end', 'user/message', 'assistant/message'):
                continue
            if ty == 'user/message':
                src = data.get('source') or {}
                c = data.get('content')
                txt = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                extra = '来源=%s  %s' % (src.get('kind'), txt[:170])
            elif ty == 'assistant/message':
                m = data.get('message') or {}
                extra = json.dumps(m.get('content'), ensure_ascii=False)[:150]
            elif ty == 'turn/end':
                extra = json.dumps(data, ensure_ascii=False)[:100]
            else:
                extra = ''
            w.write('  seq %s  %s  %-17s %s\n' % (d.get('seq'), ts(d.get('time')), ty, extra))
print('写了', out)
