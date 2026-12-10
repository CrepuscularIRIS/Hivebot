#!/usr/bin/env python3
"""把 Chief 会话记录里和某一步有关的记录原样抽出来，只在每行最前面加本地时刻（America/New_York）。
用法：python3 extract.py <session.v4.jsonl.zstd> <起 seq> <止 seq> [不抽的 source.kind，逗号分隔]
不抽 request/header（里面是整份工具清单和系统提醒，很长，和这里要看的事无关）。要装 python 的 zstandard。
每条记录是一行 JSON，和会话文件里的那一条相同；只多了行首的时刻。
"""
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import zstandard

src, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
skip = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else set()
raw = zstandard.ZstdDecompressor().stream_reader(open(src, 'rb')).read().decode('utf-8')
n = 0
for line in raw.splitlines():
    if not line.strip():
        continue
    x = json.loads(line)
    if x.get('seq') is None or not a <= x['seq'] <= b or x.get('type') == 'request/header':
        continue
    d = x.get('data') or {}
    source = d.get('source')
    if isinstance(source, dict) and source.get('kind') in skip:
        continue
    t = datetime.fromtimestamp(x['time'] / 1000, ZoneInfo('America/New_York')).strftime('%H:%M:%S.%f')[:-3]
    print(t, json.dumps(x, ensure_ascii=False))
    n += 1
print('# 抽出 %d 条（seq %d 到 %d；不含 request/header%s）' % (n, a, b, ('，不含 ' + '、'.join(sorted(skip))) if skip else ''), file=sys.stderr)
