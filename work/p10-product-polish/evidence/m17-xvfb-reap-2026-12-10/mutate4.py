#!/usr/bin/env python3
"""变异检查（第 32 轮第三版，整改复查之后）。每一项：先把要动的文件读在内存里 → 改一处 → 只跑相关的测试 → 记下哪些测试变红 →
finally 里按字节还原 → 核对 sha256。用法：mutate4.py <输出文件> [只跑这几项，逗号分开（往输出文件后面接着写）] [被改的检出，默认 /tmp/bot-wt/r32]
变异表在同目录的 mutants-r3.json。"""
import hashlib, json, pathlib, subprocess, sys, time
REPO = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else '/tmp/bot-wt/r32')     # 被改的检出（原地改、跑完还原）
OUT = pathlib.Path(sys.argv[1])
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 and sys.argv[2] else None
E = 'work/p10-product-polish/evidence/'
PATHS = {
    'LIB': 'scripts/lib/xvfb.sh', 'SETTLE': E + 'm15-wait-window-2026-12-09/scripts/settle-home.sh', 'ACCEPT': E + 'm15-wait-window-2026-12-09/scripts/accept.sh',
    'IDLE': E + 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh', 'FOOT': E + 'm2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh',
    'FI': E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh', 'PROBE': E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs',
    'NEWFI': 'scripts/fault-injection.sh',
    'UPS': [E + 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh', E + 'm3-fault-injection-2026-12-08/scripts/gui-up.sh', E + 'm2-ui-footprint-2026-12-08/scripts/gui-up.sh']}
XF, WW, PQ = 'scripts/tests/xvfb_reap_test.py', 'scripts/tests/wait_window_test.py', 'scripts/tests/fault_probe_quiet_test.py'
M = json.loads(pathlib.Path(__file__).with_name('mutants-r3.json').read_text(encoding='utf-8'))
assert len({m['id'] for m in M}) == len(M)
ALL = sorted({p for v in PATHS.values() for p in (v if isinstance(v, list) else [v])})

def log(s=''):
    with OUT.open('a', encoding='utf-8') as f:
        f.write(s + '\n'); f.flush()

def files_of(key):
    v = PATHS[key]
    return v if isinstance(v, list) else [v]

def sub(path, old, new):
    p = REPO / path; s = p.read_text(encoding='utf-8')
    assert s.count(old) == 1, (path, s.count(old), old[:60])
    p.write_text(s.replace(old, new), encoding='utf-8')

def line(path, prefix, new):
    p = REPO / path; ls = p.read_text(encoding='utf-8').split('\n')
    idx = [i for i, l in enumerate(ls) if l.startswith(prefix)]
    assert len(idx) == 1, (path, prefix[:60], idx)
    if new is None:
        del ls[idx[0]]
    else:
        ls[idx[0]] = new
    p.write_text('\n'.join(ls), encoding='utf-8')

def act(m):
    k = m['kind']
    if k == 'sub':
        sub(*files_of(m['path'])[:1], m['old'], m['neu'])
    elif k == 'each_sub':
        for p in files_of(m['path']):
            sub(p, m['old'], m['neu'])
    elif k == 'line':
        line(*files_of(m['path'])[:1], m['old'], m['neu'])
    elif k == 'each_line':
        for p in files_of(m['path']):
            line(p, m['old'], m['neu'])
    elif k == 'prepend':
        p = REPO / files_of(m['path'])[m['index']]
        p.write_text(m['text'] + p.read_text(encoding='utf-8'), encoding='utf-8')
    elif k == 'guard':      # 守卫那一行里的「exit 2」拆掉（整改复查 N5 的做法：整份跑的行为测试和收紧后的写法检查都要变红）
        p = REPO / files_of(m['path'])[0]; ls = p.read_text(encoding='utf-8').split('\n')
        idx = [i for i, l in enumerate(ls) if 'declare -F xvfb_reap_pidfile >/dev/null || {' in l]
        assert len(idx) == 1 and 'exit 2; }' in ls[idx[0]], (m['id'], idx)
        ls[idx[0]] = ls[idx[0]].replace('exit 2; }', 'true; }')
        p.write_text('\n'.join(ls), encoding='utf-8')
    else:
        raise SystemExit('不认识的改法：' + k)

if not ONLY:
    OUT.write_text('', encoding='utf-8')
    log('变异检查（整改复查之后，第三版）：开始 %s' % time.strftime('%H:%M:%S'))
    log('检出：%s（%s）' % (subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip(), REPO))
else:
    log('补跑（%s）：只跑 %s' % (time.strftime('%H:%M:%S'), '、'.join(sorted(ONLY))))
survived, not_restored = [], []
for m in M:
    if ONLY and m['id'] not in ONLY:
        continue
    snap = {x: (REPO / x).read_bytes() for x in ALL}
    before = {x: hashlib.sha256(v).hexdigest() for x, v in snap.items()}
    t0 = time.time()
    cmd = ['python3', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--tb=no', '-rf', *m['tests']]
    if m.get('k'):
        cmd += ['-k', m['k']]
    try:
        act(m)
        r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True)
        failed = [l.split(' ')[1].split('::')[-1] for l in r.stdout.splitlines() if l.startswith('FAILED ')]
        errors = [l for l in r.stdout.splitlines() if l.startswith('ERROR ')]
        tail = [l for l in r.stdout.splitlines() if ' passed' in l or ' failed' in l or ' error' in l or ' no tests ran' in l][-1:]
        status = 'KILLED' if failed or errors else 'SURVIVED'
    finally:
        for x, v in snap.items():
            (REPO / x).write_bytes(v)
        after = {x: hashlib.sha256((REPO / x).read_bytes()).hexdigest() for x in ALL}
        if after != before:
            not_restored.append(m['id'])
    left = subprocess.run(['pgrep', '-c', '-x', 'Xvfb'], capture_output=True, text=True).stdout.strip()
    log('%s  %s  %s  （%d 秒）%s' % (status, m['id'], m['what'], round(time.time() - t0), tail[0].strip() if tail else r.stdout.strip()[-200:]))
    for f in failed:
        log('        红：%s' % f)
    if errors:
        log('        收集或夹具出错：%d 条' % len(errors))
    if left not in ('', '0'):
        log('        注意：这一项跑完机器上有 %s 个 Xvfb' % left)
    if status == 'SURVIVED':
        survived.append(m['id'])
n = len([m for m in M if not ONLY or m['id'] in ONLY])
log('结束 %s；共 %d 项，存活 %d 项%s；还原后 sha256 不一致的 %d 项%s' % (
    time.strftime('%H:%M:%S'), n, len(survived), ('：' + '、'.join(survived)) if survived else '',
    len(not_restored), ('：' + '、'.join(not_restored)) if not_restored else ''))
for x in ALL:
    log('  sha256 %s  %s' % (hashlib.sha256((REPO / x).read_bytes()).hexdigest()[:12], x))
sys.exit(1 if survived or not_restored else 0)
