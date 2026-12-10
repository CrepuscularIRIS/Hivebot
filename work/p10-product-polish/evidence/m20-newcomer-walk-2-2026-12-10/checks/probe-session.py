#!/usr/bin/env python3
'''探查 DS-Bot 会话记录的格式：每个会话文件里有哪些记录类型；工具调用记在哪种记录、哪个字段里。
用法：python3 probe-session.py <.ds-bot 目录>   —— 只打印类型计数和字段名，不打印消息正文。'''
import collections, glob, json, os, sys
import zstandard
root = sys.argv[1]
files = sorted(glob.glob(os.path.join(root, '**', '*.jsonl.zstd'), recursive=True))
print('会话文件', len(files))
types = collections.Counter(); samples = {}
for f in files:
    raw = zstandard.ZstdDecompressor().stream_reader(open(f, 'rb')).read().decode('utf-8')
    for line in raw.splitlines():
        if not line.strip(): continue
        x = json.loads(line); t = x.get('type'); types[t] += 1
        if ('tool' in str(t)) and t not in samples:
            d = x.get('data') or {}
            def shape(o, depth=0):
                if isinstance(o, dict): return {k: shape(v, depth + 1) for k, v in list(o.items())[:12]} if depth < 3 else '{…}'
                if isinstance(o, list): return [shape(o[0], depth + 1)] if o else []
                return type(o).__name__
            samples[t] = shape(d)
for t, n in types.most_common(): print('%6d  %s' % (n, t))
for t, sh in samples.items(): print('---', t, json.dumps(sh, ensure_ascii=False)[:700])
