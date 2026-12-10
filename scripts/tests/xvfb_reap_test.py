r"""判据脚本要清掉「启动器替它起的那个 Xvfb」（p10 第 32 轮，K-058、K-059）。

背景：2026-12-10 合并后回测，入库的验收清单跑完，应用和引擎都是 0，机器上却多了一个 Xvfb :96。
gui-up.sh 的约定是「显示号上还没有 Xvfb 才起一个；起了就把进程号写进 XVFB_PIDFILE（设了才写），调用方收尾时清」。
清单里直接或间接调启动器的五处，只有采样脚本和崩溃恢复两份照约定做了；安顿脚本、空闲观感、界面三处核对、故障注入、
以及清单自己直接调启动器的那一步（04）都没有——以前看不出来，是因为机器上一直有一个更早的 :96 被所有判据复用。
现在清的那一下收成 scripts/lib/xvfb.sh 的一个函数，五处都接上；清单结尾多数一个 Xvfb，跑完多出来就判不过。

同一次回测还查出清单的 step() 用 cut -c 截 RESULT 行，截的是字节，汇总里出现了半个字符（K-059）。
"""
import ast
import os
import pathlib
import re
import shutil
import signal
import subprocess
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
LIB = 'scripts/lib/xvfb.sh'
M15 = 'work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts'
CALLERS = [  # 直接调 gui-up.sh、以前没清自己起的 Xvfb 的五处（采样脚本、崩溃恢复、插件可见性本来就有；m8 的 eval-049.sh 是一次性评估，没动）
    M15 + '/settle-home.sh',
    M15 + '/accept.sh',
    'work/p10-product-polish/evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh',
    'work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh',
    'work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh',
]
DEVNULL = subprocess.DEVNULL
DOLLAR = chr(36)


def allowed_roots():
    """scripts/bot-reap 只清工作目录或命令行落在这些根目录下的进程（那是有意的白名单，不改）。"""
    tree = ast.parse((REPO / 'scripts/bot-reap').read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'ALLOWED_ROOTS':
            return [e.value for e in node.value.elts]
    raise AssertionError('bot-reap 里找不到 ALLOWED_ROOTS')


def reap_allowed():
    return any(str(REPO).startswith(r) for r in allowed_roots())


def need_reap_allowed():
    if not reap_allowed():
        pytest.skip('这个检出不在 scripts/bot-reap 允许清理的根目录下（%s）：真清的那一下在这里测不了' % allowed_roots())


def xvfb_pids(disp):
    r = subprocess.run(['pgrep', '-u', str(os.getuid()), '-f', '^Xvfb ' + re.escape(disp) + '( |$)'], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def unique_display():
    # 显示号带进程号，几乎不会和别人的撞；测试收尾时只清这次测试期间新起来的那一个
    return ':%d' % (200 + os.getpid() % 700)


def start_xvfb(disp, cwd):
    p = subprocess.Popen(['Xvfb', disp, '-screen', '0', '1320x860x24'], cwd=str(cwd), stdout=DEVNULL, stderr=DEVNULL, start_new_session=True)
    for _ in range(50):
        if xvfb_pids(disp):
            break
        time.sleep(0.1)
    assert xvfb_pids(disp), '测试里的 Xvfb %s 没起来' % disp
    return xvfb_pids(disp)[0]


def kill_xvfb(disp):
    for p in xvfb_pids(disp):
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
    for _ in range(50):
        if not xvfb_pids(disp):
            return
        time.sleep(0.1)


def run_reap(pidfile, disp):
    """在仓库根目录下 source 这个库、调这个函数（和判据脚本里的用法一样）。"""
    return subprocess.run(['bash', '-c', '. "$1"; xvfb_reap_pidfile "$2" "$3" "$4"', 'bash', str(REPO / LIB), str(pidfile), disp, str(REPO)],
                          cwd=str(REPO), capture_output=True, text=True, timeout=60, env={'PATH': os.environ['PATH']})


def test_the_library_exists_and_parses():
    assert subprocess.run(['bash', '-n', str(REPO / LIB)], capture_output=True, text=True).returncode == 0


def test_it_reaps_the_xvfb_the_launcher_recorded(tmp_path):
    need_reap_allowed()
    disp = unique_display()
    pid = start_xvfb(disp, REPO)          # 真的启动器是在仓库根目录下起它的（清单先 cd 到仓库）
    try:
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 0 and r.stdout == '' and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert xvfb_pids(disp) == [], '记在 pidfile 里的 Xvfb 没被清掉'
    finally:
        kill_xvfb(disp)


def test_a_pidfile_without_a_pid_leaves_the_display_alone(tmp_path):
    """显示号上原来就有 Xvfb 时启动器什么都不写：那种情况下一行输出都不该有，原来那个也不能动。"""
    disp = unique_display()
    pid = start_xvfb(disp, tmp_path)      # 工作目录随便放：这条测试不该走到 bot-reap
    try:
        pf = tmp_path / 'xvfb.pid'
        for content in (None, '', 'abc\n', '12 34\n'):
            if content is not None:
                pf.write_text(content, encoding='utf-8')
            r = run_reap(pf, disp)
            assert r.returncode == 0 and r.stdout == '' and r.stderr == '', (content, r.returncode, r.stdout, r.stderr)
            assert xvfb_pids(disp) == [pid], content
        pf.unlink()
        r = run_reap(pf, disp)            # 文件不存在也一样
        assert r.returncode == 0 and r.stderr == '' and xvfb_pids(disp) == [pid]
    finally:
        kill_xvfb(disp)


def test_it_does_not_touch_a_pid_that_is_not_that_xvfb(tmp_path):
    """pidfile 里记的进程号必须正好是「Xvfb <显示号> -screen 0 1320x860x24」才清：进程号被别的进程 reuse 了也不能动它。"""
    s = subprocess.Popen(['sleep', '300'], stdout=DEVNULL, stderr=DEVNULL)
    disp = unique_display()
    try:
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % s.pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 0 and r.stdout == '' and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert s.poll() is None, '不是 Xvfb 的进程被清掉了'
    finally:
        s.kill()
        s.wait()


def test_it_says_so_when_the_xvfb_is_still_there(tmp_path):
    """scripts/bot-reap 只清沙箱内的进程：Xvfb 的工作目录在白名单之外时它会拒绝。这时不能不出声。"""
    disp = unique_display()
    pid = start_xvfb(disp, tmp_path)      # pytest 的临时目录不在白名单里 → bot-reap 拒绝
    try:
        if str(tmp_path).startswith(tuple(allowed_roots())):
            pytest.skip('pytest 的临时目录在 bot-reap 的白名单里，这条测试构造不出「被拒绝」')
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 0, (r.returncode, r.stderr)
        assert '没清掉自己起的 Xvfb' in r.stderr and str(pid) in r.stderr, r.stderr
        assert xvfb_pids(disp) == [pid]
    finally:
        kill_xvfb(disp)


# 像真的启动器：显示号上还没有 Xvfb 才起；起了就把进程号写进 XVFB_PIDFILE（设了才写）
LAUNCHER_LINE = ('if ! pgrep -f "^Xvfb $3( |$)" >/dev/null; then setsid nohup Xvfb "$3" -screen 0 1320x860x24 >/dev/null 2>&1 & '
                 '[ -n "' + DOLLAR + '{XVFB_PIDFILE:-}" ] && { sleep 1; pgrep -f "^Xvfb $3( |$)" | head -n 1 > "$XVFB_PIDFILE"; }; fi')


def settle_tree(tmp_path):
    """把真的安顿脚本放进一棵小树里，配一份像真的启动器的假启动器（起 Xvfb、记进程号、起替身、报窗口出来了）。"""
    root = tmp_path / 'x'
    m15, m3 = root / 'm15/scripts', root / 'm3-crash-recovery-2026-12-08/scripts'
    m15.mkdir(parents=True)
    m3.mkdir(parents=True)
    shutil.copyfile(REPO / M15 / 'settle-home.sh', m15 / 'settle-home.sh')
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\n' + LAUNCHER_LINE + '\n'
                                  'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
                                  'echo "page: DS Bot file:///x/squashfs-root/resources/app/src/start/start.html"\n', encoding='utf-8')
    (m3 / 'crash-probe.mjs').write_text('const cmd = process.argv[3];\n'
                                        'process.stdout.write(cmd === "ready" ? JSON.stringify({chief: {id: "c"}, worker: "session-1"}) : cmd === "paused-count" ? "0" : "false");\n',
                                        encoding='utf-8')
    # 假的 close-browser.mjs：等替身把自己的进程号写进 PIDFILE 之后关掉它（等法和 wait_window_test.py 里那条一样）
    (m3 / 'close-browser.mjs').write_text('import fs from "node:fs";\n'
                                          'const end = Date.now() + 15000;\n'
                                          'while (Date.now() < end) {\n'
                                          '  let pid = 0;\n'
                                          '  try { pid = Number(fs.readFileSync(process.env.PIDFILE, "utf8")) } catch (e) {}\n'
                                          '  if (pid > 0) { try { process.kill(pid, "SIGKILL") } catch (e) {} break }\n'
                                          '  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50);\n'
                                          '}\n', encoding='utf-8')
    return root, m15 / 'settle-home.sh'


def run_settle(script, root, home, disp, tmp_path):
    fake = str(tmp_path / 'x' / 'squashfs-root' / 'dsbot')
    env = {'PATH': os.environ['PATH'], 'HIVEBOT_REPO': str(REPO), 'FAKE_APP': fake,
           'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(tmp_path / 'standin.pid'),
           'SETTLE_CLOSE_WAIT': '2', 'TMPDIR': str(tmp_path)}
    return subprocess.run(['bash', str(script), str(root), str(home), disp, '9443', '240'], cwd=str(REPO), env=env,
                          capture_output=True, text=True, timeout=120), fake


def fake_app_pids(name):
    r = subprocess.run(['pgrep', '-u', str(os.getuid()), '-f', '^' + re.escape(name) + '( |$)'], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


@pytest.mark.parametrize('display_was_up', [False, True], ids=['display-was-down', 'display-was-already-up'])
def test_the_settle_script_cleans_the_xvfb_its_launcher_started_and_no_other(tmp_path, display_was_up):
    """真的安顿脚本 + 会起真 Xvfb 的假启动器，走成功那条路。显示号原来没有 Xvfb：启动器起了一个，安顿脚本退出后它必须不在；
    显示号原来就有：启动器没起，原来那个必须还在。"""
    need_reap_allowed()
    root, script = settle_tree(tmp_path)
    home = tmp_path / 'home-fresh'
    home.mkdir()
    disp = unique_display()
    old = start_xvfb(disp, REPO) if display_was_up else None
    try:
        r, fake = run_settle(script, root, home, disp, tmp_path)
        try:
            assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
            assert '安顿好了' in r.stdout and '应用和引擎=0 个' in r.stdout, r.stdout
            assert fake_app_pids(fake) == []
            assert xvfb_pids(disp) == ([old] if display_was_up else []), (display_was_up, xvfb_pids(disp), r.stderr)
            assert list(tmp_path.glob('settle-xvfb.*')) == [], '安顿脚本记 Xvfb 进程号的临时文件没删'
        finally:
            for p in fake_app_pids(fake):
                os.kill(p, signal.SIGKILL)
    finally:
        kill_xvfb(disp)


def test_every_caller_of_the_launcher_now_handles_the_xvfb():
    """五处调用方：调启动器那一行要带 XVFB_PIDFILE，收尾要调 xvfb_reap_pidfile（记的必须是同一个文件），库要 source 进来。
    行为由上面安顿脚本那条和合并后清单结尾的 Xvfb 计数守着；这里只钉住写法，防止改回去。"""
    for rel in CALLERS:
        text = (REPO / rel).read_text(encoding='utf-8')
        lines = text.splitlines()
        launch = [l for l in lines if 'gui-up.sh" ' in l and not l.lstrip().startswith('#')]
        assert launch, rel
        for l in launch:
            assert 'XVFB_PIDFILE=' in l, (rel, l[:160])
        pids = set(re.findall(r'XVFB_PIDFILE="?([^ "&|;]+)"?', text))
        assert pids, rel
        assert 'scripts/lib/xvfb.sh' in text, rel
        calls = [l for l in lines if 'xvfb_reap_pidfile ' in l and not l.lstrip().startswith('#')]
        assert calls, rel
        for l in calls:
            assert any(p in l or p.replace('$', '${') in l for p in pids), (rel, l[:160], pids)     # ${X:-…} 这种写法也算
        if 'verdict.sh' not in text and not re.search(r'^trap cleanup EXIT', text, re.M):
            assert re.search(r'^trap .*xvfb_reap_pidfile.*EXIT', text, re.M), (rel, '既没有判定库、也没有挂 cleanup 的，就得自己挂清 Xvfb 的 EXIT trap')


def test_the_checklists_last_line_counts_the_display_and_fails_when_one_is_left_behind():
    text = (REPO / M15 / 'accept.sh').read_text(encoding='utf-8')
    last = [l for l in text.splitlines() if l.startswith('echo "结束时')]
    assert len(last) == 1 and 'Xvfb' in last[0], last
    assert re.search(r'^\[ "\$FAIL_N" = 0 \] && \[ "\$X1" -le "\$X0" \]', text, re.M), '跑完多出 Xvfb 时退出码要是 1'
    assert re.search(r'^X0=\$\(xvfb_n\)', text, re.M), '起跑时要先数一遍'


def step_function_source():
    lines = (REPO / M15 / 'accept.sh').read_text(encoding='utf-8').splitlines()
    a = [i for i, l in enumerate(lines) if l.startswith('step() {')]
    assert len(a) == 1
    b = next(i for i in range(a[0], len(lines)) if lines[i] == '}')
    return '\n'.join(lines[a[0]:b + 1]) + '\n'


def test_the_checklists_summary_lines_stay_valid_utf8_however_long_the_result_line_is(tmp_path):
    """K-059：step() 把每一步最后一行 RESULT 截短了写进汇总，以前用 cut -c1-110，截的是字节——2026-12-10 合并后回测那一遍，
    summary.txt 和 run.out 里各少了半个字符，不是合法 UTF-8。现在按字符截；每一步自己的输出文件不动。"""
    (tmp_path / 'out').mkdir()
    (tmp_path / 'step.sh').write_text(step_function_source(), encoding='utf-8')
    long_line = 'RESULT: x' + '过' * 300          # 前 9 个字节是 ASCII：按字节截到 110 时，边界正好落在第 34 个「过」的中间（108 + 9 = 117 > 110）
    r = subprocess.run(['bash', '-c', '. "$1"; OUT="$2/out"; SUMMARY="$2/summary.txt"; PASS_N=0; FAIL_N=0; '
                                 'step 99-demo 0 bash -c \'printf "%s\\n" "$1"\' bash "$3"', 'bash', str(tmp_path / 'step.sh'), str(tmp_path), long_line],
                       capture_output=True, text=True, timeout=60, env={'PATH': os.environ['PATH'], 'LC_ALL': 'C'})
    assert r.returncode == 0, (r.returncode, r.stderr)
    assert long_line in (tmp_path / 'out' / '99-demo.txt').read_text(encoding='utf-8'), '每一步自己的输出被截了'
    summary = (tmp_path / 'summary.txt').read_bytes().decode('utf-8')     # 以前在这里 UnicodeDecodeError
    line = [l for l in summary.splitlines() if l.startswith('99-demo')][0]
    snippet = line[line.index('RESULT: '):]
    assert snippet == 'RESULT: x' + '过' * 101, (len(snippet), snippet[-6:])     # 按字符截到 110 个：9 个 ASCII + 101 个「过」，一个不多一个不少
    assert r.stdout.splitlines()[-1] == line, '打到屏幕上的那一行要和写进汇总的一样'
