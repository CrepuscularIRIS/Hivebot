"""Read only the archived test events. No API requests, model calls or user profiles."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / 'evidence'
ARCHIVE = EVIDENCE / 'm16-post-merge-regression-2026-12-10'


def turns(path):
    """The archive prefixes JSON lines with a timestamp and separates excerpts with #."""
    blocks = []
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        if line.startswith('#'):
            blocks.append([])
            continue
        time, record = line.split(' ', 1)
        event = json.loads(record)
        kind, data = event['type'], event['data']
        if kind == 'user/message':
            text = data['content'][0]['text']
            if text.startswith('## Memory update'):
                label = '记忆更新通知'
            elif text.startswith('## Your memory'):
                label = '开场记忆快照'
            elif text.startswith('Delegate this'):
                label = '用户派工'
            else:
                raise ValueError('Unrecognized historical message')
        elif kind == 'tool/call' and data['name'] == 'delegate_work':
            label = 'delegate_work'
        else:
            continue
        blocks[-1].append((time, event['seq'], label))
    return blocks


def check():
    traces = sorted(turns(ARCHIVE/'k057/refused.jsonl') + turns(ARCHIVE/'k057/complied.jsonl'))
    assert len(traces) == 6
    for trace in traces:
        assert sum(t[2] == '用户派工' for t in trace) == 1
        print(' → '.join(f'{t} #{seq} {what}' for t, seq, what in trace))
    assert [trace[-1][2] == 'delegate_work' for trace in traces] == [True, True, False, False, True, True]
    for folder, expected in [('run',['ABORTED','FAIL']),('rerun',['PASS','PASS'])]:
        for name, result in zip(['05-crash-recovery','06-idle-look'],expected):
            text = (ARCHIVE/folder/'out'/f'{name}.txt').read_text(encoding='utf-8')
            assert 'RESULT: ' + result in text
            print(folder, name, result)
    for name in ['burst', 'burst-recheck', 'burst-fixed']:
        text = (ROOT/'windows-native/pstack'/f'{name}.txt').read_text(encoding='utf-8')
        ids = re.findall(r'^PASS Fixture-\d+ .+ unique result (\d+) memory present', text, re.M)
        assert list(map(int,ids)) == list(range(1,21))
        fixed = name == 'burst-fixed'
        assert ('AssertionError: No automatic review' in text) == (not fixed)
        assert ('isolated memory' in text and 'retained team and group memory' in text) == fixed
        print(name, len(ids), 'group preference retained after restart' if fixed else 'first preference not confirmed')
    boot = EVIDENCE/'m1-chief-native-2026-12-08'
    old = (boot/'mutation-old-plugin-a6-a7-fail.txt').read_text(encoding='utf-8')
    new = (boot/'fresh-boot-047.txt').read_text(encoding='utf-8')
    assert 'A6 FAIL' in old and 'A7 FAIL' in old
    assert 'A6 final: no-echo=ok plugin_messages=0' in new
    assert 'after restart: chief-native=ok' in new and 'prompt_chars=19801 tools=51' in new
    print('Chief: old plugin failed A6/A7, patched build preserved native session')
    print('PASS archived evidence only')


if __name__ == '__main__':
    check()
