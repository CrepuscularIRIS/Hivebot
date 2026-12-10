#!/usr/bin/env python3
"""mutate4.py 的锚点预检：每个变异要动的地方在文件里正好一处。"""
import json, pathlib, sys
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/bot-wt/r32')
sys.argv = [sys.argv[0], '/dev/null', '', str(REPO)]
src = pathlib.Path(__file__).with_name('mutate4.py').read_text(encoding='utf-8')
head = src[:src.index("if not ONLY:")]
ns = {'__file__': str(pathlib.Path(__file__).with_name('mutate4.py'))}
exec(compile(head, 'mutate4-head', 'exec'), ns)
M, files_of = ns['M'], ns['files_of']
bad = 0
for m in M:
    if m['kind'] == 'guard':
        for p in files_of(m['path']):
            ls = (REPO / p).read_text(encoding='utf-8').split('\n')
            idx = [i for i, l in enumerate(ls) if 'declare -F xvfb_reap_pidfile >/dev/null || {' in l]
            ok = len(idx) == 1 and 'exit 2; }' in ls[idx[0]]
    elif m['kind'] == 'prepend':
        ok = (REPO / files_of(m['path'])[m['index']]).exists()
    else:
        ok = True
        for p in files_of(m['path']):
            t = (REPO / p).read_text(encoding='utf-8')
            if m['kind'] in ('line', 'each_line'):
                ok &= sum(1 for l in t.split('\n') if l.startswith(m['old'])) == 1
            else:
                ok &= t.count(m['old']) == 1
    if not ok:
        bad += 1
        print('BAD', m['id'], m['path'])
print('变异', len(M), '项；锚点不对的：', bad)
sys.exit(1 if bad else 0)
