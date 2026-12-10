#!/usr/bin/env python3
"""K-060 的变异检查：把「等整个 home 安静」一处一处拆掉，看测试会不会变红。finally 里还原，还原后比对 sha256。"""
import hashlib, os, subprocess, sys, time
REPO, OUT = sys.argv[1], sys.argv[2]
E = 'work/p10-product-polish/evidence/'
MUTS = [
    ('Q1', E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs', "const QUIET = v => !!v && v.act === '-' && (v.others || []).length === 0", "const QUIET = v => !!v && v.act === '-'",
     'QUIET 不看别的 Bot（退回「Chief 空闲就算安静」）'),
    ('Q2', E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs', "const OTHERS = v => (v.bots || []).filter(b => b.sessionId && b.sessionId !== (CHIEF(v) || {}).sessionId && (v.activity || {})[b.sessionId])",
     "const OTHERS = v => (v.bots || []).filter(b => b.sessionId && (v.activity || {})[b.sessionId])", 'OTHERS 不把 Chief 排除掉'),
    ('Q3', E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh', 'I=$(PROBE wait-quiet 240000)', 'I=$(PROBE wait-idle 240000)',
     '旧入口的对照一步退回 wait-idle'),
    ('Q4', 'scripts/fault-injection.sh', 'I=$(PROBE wait-quiet 240000)', 'I=$(PROBE wait-idle 240000)',
     '新入口的对照一步退回 wait-idle'),
    ('Q5', E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh', "quiet*|*'->quiet '*) ok \"G0 空下来了", "quiet*) ok \"G0 空下来了",
     '分支不认「先忙后静」那种输出'),
    ('Q6', E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs', '      if (QUIET(v)) { calm++ } else { calm = 0;', '      if (v) { calm++ } else { calm = 0;',
     'wait-quiet 里不用 QUIET 判断（读到状态就算安静）'),
    ('Q7', E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs', "const STATE = '(async () => { const CHIEF = ' + CHIEF + '; const OTHERS = ' + OTHERS + '; const r = await fetch(", "const STATE = '(async () => { const r = await fetch(",
     '送进页面的那串文字不带 CHIEF、OTHERS 的定义（07:06 实跑撞上的那个错）'),
]
def sha(b): return hashlib.sha256(b).hexdigest()
log = []
for name, rel, old, new, what in MUTS:
    p = os.path.join(REPO, rel); orig = open(p, 'rb').read()
    assert orig.count(old.encode()) == 1, (name, orig.count(old.encode()))
    try:
        open(p, 'wb').write(orig.replace(old.encode(), new.encode()))
        r = subprocess.run(['python3', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'scripts/tests/fault_probe_quiet_test.py', '--tb=no', '-rf'],
                           cwd=REPO, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()
        failed = [l.split('::')[-1].split(' ')[0] for l in tail if l.startswith('FAILED')]
        line = [l for l in tail if ' passed' in l or ' failed' in l][-1]
        log.append('%s %s  %s\n    变异：%s\n    变红的测试：%s\n    pytest 末行：%s' % (name, 'KILLED' if failed else 'SURVIVED', rel, what, '、'.join(failed) or '无', line))
        print(log[-1], flush=True)
    finally:
        open(p, 'wb').write(orig)
        assert sha(open(p, 'rb').read()) == sha(orig), name
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'mutation-quiet.txt'), 'w', encoding='utf-8').write('\n\n'.join(log) + '\n\n七项都还原了（逐个比对 sha256 相同）。结束：%s\n' % time.strftime('%H:%M:%S'))
