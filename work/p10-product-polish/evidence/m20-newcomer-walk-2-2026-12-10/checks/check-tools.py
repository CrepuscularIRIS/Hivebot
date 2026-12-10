#!/usr/bin/env python3
'''数 DS-Bot 各个会话里实际调用过的工具（会话记录里 type=tool/call 的记录）。
用法：python3 check-tools.py <.ds-bot 目录> [会话文件名或路径的片段]
只打印每个会话的工具调用计数和 ask_user 类调用数，不打印消息正文。'''
import collections, glob, json, os, sys
import zstandard
root = sys.argv[1]; needle = sys.argv[2] if len(sys.argv) > 2 else ''
files = sorted(glob.glob(os.path.join(root, '**', '*.jsonl.zstd'), recursive=True))
print('会话文件数：', len(files))
total_ask = 0
for f in files:
    raw = zstandard.ZstdDecompressor().stream_reader(open(f, 'rb')).read().decode('utf-8')
    calls = collections.Counter(); first = last = None; title = ''
    for line in raw.splitlines():
        if not line.strip(): continue
        x = json.loads(line); t = x.get('type'); d = x.get('data') or {}
        if t == 'tool/call': calls[d.get('name')] += 1
        if t == 'session/title': title = str(d.get('title') or d)
        if t in ('user/message', 'assistant/message'):
            tm = x.get('time'); first = min(first or tm, tm); last = max(last or tm, tm)
    if needle and needle not in f: continue
    ask = sum(n for k, n in calls.items() if str(k).startswith('ask_user')); total_ask += ask
    print('%s  调用 %d 次：%s  | ask_user 类：%d' % (os.path.relpath(f, root)[:70], sum(calls.values()),
          dict(calls.most_common(8)), ask))
print('ask_user 类调用合计：', total_ask)
