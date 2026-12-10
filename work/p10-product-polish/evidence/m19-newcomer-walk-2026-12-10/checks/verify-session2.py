#!/usr/bin/env python3
import glob, re, zstandard
H = '/tmp/r33-newcomer/home/.ds-bot/sessions'
n = 0
for p in glob.glob(H + '/**/session.v4.jsonl.zstd', recursive=True):
    s = zstandard.ZstdDecompressor().stream_reader(open(p, 'rb')).read().decode('utf-8', 'replace')
    hits = sorted(set(re.findall(r'"(?:name|toolName|tool)"\s*:\s*"([A-Za-z_]+)"', s)))
    print(p.split('/')[-2][9:17], 'ask_user_question 出现', s.count('ask_user_question'), '次；出现过的工具名:', hits[:14])
    n += s.count('ask_user_question')
print('合计', n)
print('=== 界面代码里 New Bot 的上下文')
for f in sorted(glob.glob('/tmp/bot-demo-047/squashfs-root/resources/app/ui/dist/assets/settings-*.js'))[:3]:
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in list(re.finditer(r'New Bot', s))[:6]:
        print('  ', f.split('/')[-1], '…' + s[max(0, m.start() - 90): m.end() + 70].replace('\n', ' ') + '…')
