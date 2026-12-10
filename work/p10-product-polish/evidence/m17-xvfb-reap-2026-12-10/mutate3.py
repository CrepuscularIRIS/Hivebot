#!/usr/bin/env python3
"""返修之后的变异检查（PR #61 只读审查的 R1–R6，加上这次新写的测试各守什么）。
每一项：先把要动的文件读在内存里 → 改一处 → 跑相关的那份测试 → 记下哪些测试变红 → finally 里按字节还原 → 核对 sha256 和动手前一样。"""
import hashlib
import pathlib
import subprocess
import sys
import time

REPO = pathlib.Path('/tmp/bot-wt/r32')
E = 'work/p10-product-polish/evidence/'
SETTLE, ACCEPT = E + 'm15-wait-window-2026-12-09/scripts/settle-home.sh', E + 'm15-wait-window-2026-12-09/scripts/accept.sh'
IDLE = E + 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh'
FOOT = E + 'm2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh'
FI = E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh'
PROBE = E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs'
UPS = [E + 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh', E + 'm3-fault-injection-2026-12-08/scripts/gui-up.sh', E + 'm2-ui-footprint-2026-12-08/scripts/gui-up.sh']
LIB = 'scripts/lib/xvfb.sh'
NEWFI = 'scripts/fault-injection.sh'
PATHS = sorted(set([LIB, SETTLE, ACCEPT, IDLE, FOOT, FI, PROBE, NEWFI, *UPS]))
XF = 'scripts/tests/xvfb_reap_test.py'
WW = 'scripts/tests/wait_window_test.py'
PQ = 'scripts/tests/fault_probe_quiet_test.py'
OUT = pathlib.Path(sys.argv[1])
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None      # 只跑这几项，往输出文件后面接着写
if not ONLY:
    OUT.write_text('', encoding='utf-8')
DS = chr(36)


def log(s=''):
    with OUT.open('a', encoding='utf-8') as f:
        f.write(s + '\n')
        f.flush()


def sub(path, old, new):          # 替换一段正好出现一次的文字
    p = REPO / path
    s = p.read_text(encoding='utf-8')
    assert s.count(old) == 1, (path, s.count(old), old[:60])
    p.write_text(s.replace(old, new), encoding='utf-8')


def line(path, prefix, new):      # 换掉（或删掉，new=None）正好一行
    p = REPO / path
    ls = p.read_text(encoding='utf-8').split('\n')
    idx = [i for i, l in enumerate(ls) if l.startswith(prefix)]
    assert len(idx) == 1, (path, prefix[:60], idx)
    if new is None:
        del ls[idx[0]]
    else:
        ls[idx[0]] = new
    p.write_text('\n'.join(ls), encoding='utf-8')


def each(paths, fn, *a):
    for x in paths:
        fn(x, *a)


def prepend(path, text):
    p = REPO / path
    p.write_text(text + p.read_text(encoding='utf-8'), encoding='utf-8')


STEP_PY = '''python3 -c 'import sys; print(sys.stdin.buffer.read().decode("utf-8", "replace").rstrip()[:110])''' + chr(39)
M = [  # (编号, 改了什么, 动作, 要跑的测试文件)
    ('R1', '界面核对：cleanup 之后又挂一个 trap，把清 Xvfb 的顶掉', lambda: sub(FOOT, 'trap cleanup EXIT   # 起来了', 'trap cleanup EXIT\ntrap \'rm -f "${XYERR:-}"\' EXIT   # 起来了'), [XF]),
    ('R2', '清单结尾：X1 不再数，直接等于 X0', lambda: sub(ACCEPT, 'X1=$(xvfb_n)\n', 'X1=$X0\n'), [XF]),
    ('R3', '清单：04 之前不删上一次留下的 pidfile', lambda: sub(ACCEPT, 'XVF04="$R/xvfb-04.pid"; rm -f "$XVF04"', 'XVF04="$R/xvfb-04.pid"'), [XF]),
    ('R4', '空闲观感：cleanup 里不清 Xvfb', lambda: line(IDLE, '  xvfb_reap_pidfile "$SHOTS/xvfb.pid"', None), [XF]),
    ('R5', '探针：waitQuiet 不安静之后不重数', lambda: sub(PROBE, 'else { calm = 0; was = ', 'else { was = '), [PQ]),
    ('R6', '清单：xvfb_n 换成恒 0', lambda: line(ACCEPT, 'xvfb_n() {', 'xvfb_n() { echo 0; }'), [XF]),
    ('N1', '安顿脚本：on_exit 不关应用', lambda: sub(SETTLE, '  [ "$CLOSED" = 1 ] || close_app\n', '  :\n'), [XF]),
    ('N2', '安顿脚本：不挂 INT/TERM/HUP 的 trap', lambda: line(SETTLE, "trap 'exit 143' INT TERM HUP", None), [XF]),
    ('N3', '库：读完不删 pidfile', lambda: sub(LIB, '; rm -f -- "$f" 2>/dev/null\n', '\n'), [XF]),
    ('N4', '库：提示里不带 bot-reap 的原话', lambda: sub(LIB, 'scripts/bot-reap 说：${why:-（它什么都没说）}', 'scripts/bot-reap 拒绝了'), [XF]),
    ('N5', '库：没清掉也返回 0', lambda: sub(LIB, '    return 1\n', '    return 0\n'), [XF]),
    ('N6', '界面核对：被打断时不关应用', lambda: sub(FOOT, '  if [ "$DONE" != 1 ]; then', '  if false; then'), [XF]),
    ('N7', '故障注入：launch 成功之后不把收尾换成 on_exit', lambda: line(FI, '  trap on_exit EXIT', None), [XF]),
    ('N8', '故障注入：on_exit 只关应用、不停转发', lambda: sub(FI, 'then close_app; proxy_stop; fi', 'then close_app; fi'), [XF]),
    ('N9', '启动器三份：不先 cd 到仓库根', lambda: each(UPS, line, 'cd "$REPO"', None), [WW]),
    ('N10', '启动器：只改一份（三份不再逐字节相同）', lambda: prepend(UPS[2], '# 只改了这一份\n'), [WW]),
    ('N11', '安顿脚本：source 之后不确认函数在', lambda: sub(SETTLE, 'declare -F xvfb_reap_pidfile >/dev/null || {', 'true || {'), [XF]),
    ('N12', '判定库版故障注入：收尾里不清 Xvfb', lambda: sub(NEWFI, '  xvfb_reap_pidfile "$XVFB_PIDFILE" "$DISP" "$REPO"   #', '  :   #'), [XF]),
    ('N13', '界面核对：结尾关过之后不记 DONE', lambda: sub(FOOT, '; DONE=1; sleep 4', '; sleep 4'), [XF]),
    ('N14', '清单：step() 换回按字节截', lambda: sub(ACCEPT, STEP_PY, 'cut -c1-110'), [XF]),
    ('N15', '清单：结尾不再看多没多出 Xvfb', lambda: sub(ACCEPT, '[ "$FAIL_N" = 0 ] && [ "$X1" -le "$X0" ]', '[ "$FAIL_N" = 0 ]'), [XF]),
    ('N16', '安顿脚本：不挂 on_exit', lambda: line(SETTLE, 'trap on_exit EXIT', None), [XF]),
    ('N17', '界面核对：起来了之后不把收尾换成 cleanup', lambda: line(FOOT, 'trap cleanup EXIT', None), [XF]),
    ('N18', '库：清之前不看命令行是不是那个 Xvfb', lambda: sub(LIB, '''  [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ] || return 0
''', ''), [XF]),
    ('N19', '故障注入：一开始就挂 on_exit（会去关别人的应用、停别人的转发）', lambda: sub(FI, 'trap \'xvfb_reap_pidfile "$XVF" "$DISP" "$REPO"\' EXIT', 'trap on_exit EXIT'), [XF]),
    ('N20', '界面核对：收尾不看 DONE，关过的再关一次', lambda: sub(FOOT, '  if [ "$DONE" != 1 ]; then', '  if true; then'), [XF]),
]
assert len(M) == 26 and [m[0] for m in M] == ['R%d' % i for i in range(1, 7)] + ['N%d' % i for i in range(1, 21)], [m[0] for m in M]
if ONLY:
    M = [m for m in M if m[0] in ONLY]
    log('')
    log('补跑（%s）：只跑 %s。上一遍在第 18 项中止——往列表里插 N19、N20 时插进了 N18 的三引号字符串里，N18 的锚点跟着变了；修好脚本后只补跑这三项' % (time.strftime('%H:%M:%S'), '、'.join(sorted(ONLY))))
else:
    log('变异检查（返修之后）：开始 %s' % time.strftime('%H:%M:%S'))
log('检出：%s（未提交的返修在 %s）' % (subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip(), REPO))
survived, not_restored = [], []
for mid, what, act, tests in M:
    snap = {x: (REPO / x).read_bytes() for x in PATHS}
    before = {x: hashlib.sha256(v).hexdigest() for x, v in snap.items()}
    t0 = time.time()
    try:
        act()
        r = subprocess.run(['python3', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--tb=no', '-rf', *tests], cwd=str(REPO), capture_output=True, text=True)
        failed = [l.split(' ')[1].split('::')[-1] for l in r.stdout.splitlines() if l.startswith('FAILED ')]
        errors = [l for l in r.stdout.splitlines() if l.startswith('ERROR ')]
        tail = [l for l in r.stdout.splitlines() if ' passed' in l or ' failed' in l or ' error' in l][-1:]
        status = 'KILLED' if failed or errors else 'SURVIVED'
    finally:
        for x, v in snap.items():
            (REPO / x).write_bytes(v)
        after = {x: hashlib.sha256((REPO / x).read_bytes()).hexdigest() for x in PATHS}
        if after != before:
            not_restored.append(mid)
    left = subprocess.run(['pgrep', '-c', '-x', 'Xvfb'], capture_output=True, text=True).stdout.strip()
    log('%s  %s  %s  （%d 秒）%s' % (status, mid, what, round(time.time() - t0), tail[0].strip() if tail else r.stdout.strip()[-200:]))
    for f in failed:
        log('        红：%s' % f)
    if errors:
        log('        收集或夹具出错：%d 条' % len(errors))
    if left not in ('', '0'):
        log('        注意：这一项跑完机器上有 %s 个 Xvfb' % left)
    if status == 'SURVIVED':
        survived.append(mid)
log('结束 %s；共 %d 项，存活 %d 项%s；还原后 sha256 不一致的 %d 项%s' % (
    time.strftime('%H:%M:%S'), len(M), len(survived), ('：' + '、'.join(survived)) if survived else '',
    len(not_restored), ('：' + '、'.join(not_restored)) if not_restored else ''))
for x in PATHS:
    log('  sha256 %s  %s' % (hashlib.sha256((REPO / x).read_bytes()).hexdigest()[:12], x))
