r"""判据脚本要清掉「启动器替它起的那个 Xvfb」（p10 第 32 轮，K-058、K-059）。

背景：2026-12-10 合并后回测，入库的验收清单跑完，应用和引擎都是 0，机器上却多了一个 Xvfb :96。
gui-up.sh 的约定是「显示号上还没有 Xvfb 才起一个；起了就把进程号写进 XVFB_PIDFILE（设了才写），调用方收尾时清」。
清单里直接或间接调启动器的五处，只有采样脚本和崩溃恢复两份照约定做了；安顿脚本、空闲观感、界面三处核对、故障注入、
以及清单自己直接调启动器的那一步（04）都没有——以前看不出来，是因为机器上一直有一个更早的 :96 被所有判据复用。
现在清的那一下收成 scripts/lib/xvfb.sh 的一个函数，五处都接上；清单结尾多数一个 Xvfb，跑完多出来就判不过。

同一次回测还查出清单的 step() 用 cut -c 截 RESULT 行，截的是字节，汇总里出现了半个字符（K-059）。

2026-12-10 只读审查（PR #61）指出第一版的测试只钉写法，它自己做的六项变异全部存活：后挂一个 trap 把清 Xvfb 的顶掉、
清单结尾不再数、pidfile 不先删、收尾函数里不清、清单的计数函数换成恒 0、探针的循环不重数（最后一条在 fault_probe_quiet_test.py）。
所以除了写法，这里还把几段代码原样抽出来配替身执行：三份判据的收尾函数（被打断时先关应用、再清 Xvfb）、
清单的结尾（多出 Xvfb 就退出 1）、清单的计数函数（真的去数一个真的 Xvfb）；安顿脚本则整份跑一遍、中途打断它。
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
E = 'work/p10-product-polish/evidence/'
M15 = E + 'm15-wait-window-2026-12-09/scripts'
SETTLE = M15 + '/settle-home.sh'
ACCEPT = M15 + '/accept.sh'
IDLE = E + 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh'
FOOT = E + 'm2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh'
FI = E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh'
CALLERS = [  # 直接调 gui-up.sh、以前没清自己起的 Xvfb 的五处（采样脚本、崩溃恢复、插件可见性本来就有；m8 的 eval-049.sh 是一次性评估，没动）
    SETTLE, ACCEPT, IDLE, FOOT, FI,
]
LAUNCHERS = [  # 启动器的三份实体拷贝（第四份是符号链接）
    E + 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh', E + 'm3-fault-injection-2026-12-08/scripts/gui-up.sh', E + 'm2-ui-footprint-2026-12-08/scripts/gui-up.sh']
DEVNULL = subprocess.DEVNULL
DOLLAR = chr(36)
APP_PATTERN = "'^/[^ ]*/squashfs-root/dsbot( |$)'"   # 各份判据数「DS-Bot 的主进程」用的正则（看命令行开头）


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
    wait_for(lambda: xvfb_pids(disp), 10)
    assert xvfb_pids(disp), '测试里的 Xvfb %s 没起来' % disp
    return xvfb_pids(disp)[0]


def kill_xvfb(disp):
    for p in xvfb_pids(disp):
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
    wait_for(lambda: not xvfb_pids(disp), 10)


def wait_for(cond, secs=15):
    end = time.monotonic() + secs
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(0.1)
    return cond()


def run_reap(pidfile, disp):
    """在仓库根目录下 source 这个库、调这个函数（和判据脚本里的用法一样）。"""
    return subprocess.run(['bash', '-c', '. "$1"; xvfb_reap_pidfile "$2" "$3" "$4"', 'bash', str(REPO / LIB), str(pidfile), disp, str(REPO)],
                          cwd=str(REPO), capture_output=True, text=True, timeout=60, env={'PATH': os.environ['PATH']})


def bash_function(text, name):
    """脚本里 name() { … } 那一段的源码：一行写完的、多行的都行（多行的到单独一行的 } 为止）。"""
    lines = text.splitlines()
    a = [i for i, l in enumerate(lines) if re.match(r'^%s\(\) \{' % re.escape(name), l)]
    assert len(a) == 1, ('脚本里 %s() { 的定义不是正好一个' % name, a)
    first = lines[a[0]]
    if '}' in first[first.index('{') + 1:]:
        return first + '\n'
    end = next(i for i in range(a[0] + 1, len(lines)) if lines[i] == '}')
    return '\n'.join(lines[a[0]:end + 1]) + '\n'


def test_the_library_exists_and_parses():
    assert subprocess.run(['bash', '-n', str(REPO / LIB)], capture_output=True, text=True).returncode == 0


def test_it_reaps_the_xvfb_the_launcher_recorded(tmp_path):
    need_reap_allowed()
    disp = unique_display()
    pid = start_xvfb(disp, REPO)          # 启动器在仓库根目录下起它（第 32 轮只读审查之后，不管调用方当时在哪个目录）
    try:
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 0 and r.stdout == '' and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert xvfb_pids(disp) == [], '记在 pidfile 里的 Xvfb 没被清掉'
        assert not pf.exists(), 'pidfile 读完没删：留着上一次的进程号没好处'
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
            assert not pf.exists(), (content, '空的、记的不是进程号的 pidfile 也一并删掉')
    finally:
        kill_xvfb(disp)


def test_it_does_not_touch_a_pid_that_is_not_that_xvfb(tmp_path):
    """pidfile 里记的进程号必须正好是「Xvfb <显示号> -screen 0 1320x860x24」才清：进程号被别的进程用了也不能动它。"""
    s = subprocess.Popen(['sleep', '300'], stdout=DEVNULL, stderr=DEVNULL)
    disp = unique_display()
    try:
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % s.pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 0 and r.stdout == '' and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert s.poll() is None, '不是 Xvfb 的进程被清掉了'
        assert not pf.exists()
    finally:
        s.kill()
        s.wait()


def test_it_says_so_and_passes_on_what_bot_reap_said_when_the_xvfb_is_still_there(tmp_path):
    """scripts/bot-reap 只清沙箱内的进程：Xvfb 的工作目录在白名单之外时它会拒绝。这时不能不出声，也不能把原因写死——带上它的原话，返回 1。"""
    disp = unique_display()
    pid = start_xvfb(disp, tmp_path)      # pytest 的临时目录不在白名单里 → bot-reap 拒绝
    try:
        if str(tmp_path).startswith(tuple(allowed_roots())):
            pytest.skip('pytest 的临时目录在 bot-reap 的白名单里，这条测试构造不出「被拒绝」')
        pf = tmp_path / 'xvfb.pid'
        pf.write_text('%d\n' % pid, encoding='utf-8')
        r = run_reap(pf, disp)
        assert r.returncode == 1, (r.returncode, r.stderr)
        assert '没清掉自己起的 Xvfb' in r.stderr and str(pid) in r.stderr, r.stderr
        assert '不在沙箱内' in r.stderr and 'cwd=' in r.stderr, '提示里要带 scripts/bot-reap 的原话（它写着进程的工作目录）：' + r.stderr
        assert r.stderr.count('\n') == 1, r.stderr      # 一行
        assert xvfb_pids(disp) == [pid]
        assert not pf.exists()
    finally:
        kill_xvfb(disp)


# 像真的启动器：显示号上还没有 Xvfb 才起；起了就把进程号写进 XVFB_PIDFILE（设了才写）
LAUNCHER_LINE = ('if ! pgrep -f "^Xvfb $3( |$)" >/dev/null; then setsid nohup Xvfb "$3" -screen 0 1320x860x24 >/dev/null 2>&1 & '
                 '[ -n "' + DOLLAR + '{XVFB_PIDFILE:-}" ] && { sleep 1; pgrep -f "^Xvfb $3( |$)" | head -n 1 > "$XVFB_PIDFILE"; }; fi')


def settle_tree(tmp_path):
    """把真的安顿脚本放进一棵小树里，配一份像真的启动器的假启动器（起 Xvfb、记进程号、起替身、报窗口出来了）。
    假探针：SETTLE_FAKE_BUSY=1 时永远说 worker 还在干活（用来看安顿脚本等不到的时候被打断会怎样）。"""
    root = tmp_path / 'x'
    m15, m3 = root / 'm15/scripts', root / 'm3-crash-recovery-2026-12-08/scripts'
    m15.mkdir(parents=True)
    m3.mkdir(parents=True)
    shutil.copyfile(REPO / SETTLE, m15 / 'settle-home.sh')
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\n'
                                  '[ -z "${SETTLE_LAUNCHER_RC:-}" ] || { echo "gui-up.sh：读不到网关 key，所以什么都没起（退出码 ${SETTLE_LAUNCHER_RC}）" >&2; exit "$SETTLE_LAUNCHER_RC"; }\n'
                                  + LAUNCHER_LINE + '\n'
                                  'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
                                  'echo "page: DS Bot file:///x/squashfs-root/resources/app/src/start/start.html"\n', encoding='utf-8')
    (m3 / 'crash-probe.mjs').write_text('const cmd = process.argv[3];\n'
                                        'const busy = process.env.SETTLE_FAKE_BUSY ? "true" : "false";\n'
                                        'process.stdout.write(cmd === "ready" ? JSON.stringify({chief: {id: "c"}, worker: "session-1"}) : cmd === "paused-count" ? "0" : busy);\n',
                                        encoding='utf-8')
    # 假的 close-browser.mjs：等替身把自己的进程号写进 PIDFILE 之后关掉它（等法和 wait_window_test.py 里那条一样）
    # 每次被调用都往 CLOSE_LOG（设了才记）里记一行：测试据此看收尾有没有往端口上说 Browser.close
    (m3 / 'close-browser.mjs').write_text('import fs from "node:fs";\n'
                                          'if (process.env.CLOSE_LOG) fs.appendFileSync(process.env.CLOSE_LOG, "close-browser " + process.argv[2] + "\\n");\n'
                                          'const end = Date.now() + 15000;\n'
                                          'while (Date.now() < end) {\n'
                                          '  let pid = 0;\n'
                                          '  try { pid = Number(fs.readFileSync(process.env.PIDFILE, "utf8")) } catch (e) {}\n'
                                          '  if (pid > 0) { try { process.kill(pid, "SIGKILL") } catch (e) {} break }\n'
                                          '  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50);\n'
                                          '}\n', encoding='utf-8')
    return root, m15 / 'settle-home.sh'


def settle_env(root, home, disp, tmp_path, busy=False):
    return {'PATH': os.environ['PATH'], 'HIVEBOT_REPO': str(REPO), 'FAKE_APP': str(tmp_path / 'x' / 'squashfs-root' / 'dsbot'),
            'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(tmp_path / 'standin.pid'),
            'SETTLE_CLOSE_WAIT': '2', 'TMPDIR': str(tmp_path), 'SETTLE_FAKE_BUSY': '1' if busy else '', 'CLOSE_LOG': str(tmp_path / 'close.log')}


def fake_app_pids(name):
    r = subprocess.run(['pgrep', '-u', str(os.getuid()), '-f', '^' + re.escape(name) + '( |$)'], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def kill_app(name):
    for p in fake_app_pids(name):
        os.kill(p, signal.SIGKILL)
    wait_for(lambda: fake_app_pids(name) == [], 10)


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
    env = settle_env(root, home, disp, tmp_path)
    try:
        r = subprocess.run(['bash', str(script), str(root), str(home), disp, '9443', '240'], cwd=str(REPO), env=env,
                           capture_output=True, text=True, timeout=120)
        try:
            assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
            assert '安顿好了' in r.stdout and '应用和引擎=0 个' in r.stdout, r.stdout
            assert fake_app_pids(env['FAKE_APP']) == []
            assert xvfb_pids(disp) == ([old] if display_was_up else []), (display_was_up, xvfb_pids(disp), r.stderr)
            assert list(tmp_path.glob('settle-xvfb.*')) == [], '安顿脚本记 Xvfb 进程号的临时文件没删'
            assert r.stdout.count('收尾：') == 1, '正常那条路上只收尾一次：' + r.stdout
        finally:
            kill_app(env['FAKE_APP'])
    finally:
        kill_xvfb(disp)


def test_the_settle_script_closes_its_app_and_reaps_the_xvfb_when_it_is_interrupted(tmp_path):
    """安顿脚本等不到 worker 空闲的时候被打断（给脚本自己发 SIGTERM）：要先关掉它起的应用，再清它起的 Xvfb，退出 143。
    只读审查指出：以前只有清 Xvfb 的 EXIT trap，应用是 setsid 起的、收不到这个信号，于是显示服务器没了、应用还在。"""
    need_reap_allowed()
    root, script = settle_tree(tmp_path)
    home = tmp_path / 'home-fresh'
    home.mkdir()
    disp = unique_display()
    env = settle_env(root, home, disp, tmp_path, busy=True)
    p = subprocess.Popen(['bash', str(script), str(root), str(home), disp, '9443', '240'], cwd=str(REPO), env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert wait_for(lambda: pathlib.Path(env['PIDFILE']).exists() and xvfb_pids(disp) and fake_app_pids(env['FAKE_APP']), 60), '界面没起来，没法打断'
        p.send_signal(signal.SIGTERM)
        out, err = p.communicate(timeout=90)
        try:
            assert p.returncode == 143, (p.returncode, out, err)
            assert '安顿好了' not in out and '收尾：' not in out, out          # 没安顿好；打断那条路上只关不说
            assert fake_app_pids(env['FAKE_APP']) == [], '被打断之后它起的应用还活着'
            assert xvfb_pids(disp) == [], '被打断之后 Xvfb 还在'
            assert pathlib.Path(env['CLOSE_LOG']).exists(), '没有往调试口说 Browser.close，应用不会自己退'
            assert xvfb_pids(disp) == [], '被打断之后它起的 Xvfb 还在'
            assert list(tmp_path.glob('settle-xvfb.*')) == []
        finally:
            kill_app(env['FAKE_APP'])
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate()
        kill_xvfb(disp)


def test_the_settle_script_does_not_close_anything_when_the_launcher_started_nothing(tmp_path):
    """整改复查 N2：启动器读不到 key（退出码 3）时什么都没起，安顿脚本原样带出 3。这时收尾不能往端口上说 Browser.close——
    端口上可能是别的 home 的应用（close-browser.mjs 不认 home）。这个 home 上没有应用和引擎，就什么都不发。"""
    need_reap_allowed()
    root, script = settle_tree(tmp_path)
    home = tmp_path / 'home-fresh'
    home.mkdir()
    disp = unique_display()
    env = dict(settle_env(root, home, disp, tmp_path), SETTLE_LAUNCHER_RC='3')
    r = subprocess.run(['bash', str(script), str(root), str(home), disp, '9443', '240'], cwd=str(REPO), env=env, capture_output=True, text=True, timeout=60)
    try:
        assert r.returncode == 3 and '启动器的退出码 3' in r.stderr, (r.returncode, r.stdout, r.stderr)
        assert not pathlib.Path(env['CLOSE_LOG']).exists(), '什么都没起，却往端口上说了 Browser.close'
        assert fake_app_pids(env['FAKE_APP']) == [] and xvfb_pids(disp) == []
    finally:
        kill_app(env['FAKE_APP'])
        kill_xvfb(disp)


@pytest.mark.parametrize('lib_text', ['', '#!/usr/bin/env bash\nxvfb_reap_other() { :; }\n'], ids=['empty', 'another-function'])
def test_the_settle_script_refuses_to_start_when_the_library_has_no_such_function(tmp_path, lib_text):
    """库文件在、里面没有这个函数（空的，或者不是这一份）：什么都还没起就退出 2。只读审查指出以前只查文件在不在。"""
    root, script = settle_tree(tmp_path)
    home = tmp_path / 'home-fresh'
    home.mkdir()
    bad = tmp_path / 'badrepo/scripts/lib'
    bad.mkdir(parents=True)
    (bad / 'xvfb.sh').write_text(lib_text, encoding='utf-8')
    disp = unique_display()
    env = dict(settle_env(root, home, disp, tmp_path), HIVEBOT_REPO=str(tmp_path / 'badrepo'))
    r = subprocess.run(['bash', str(script), str(root), str(home), disp, '9443', '240'], cwd=str(REPO), env=env, capture_output=True, text=True, timeout=60)
    try:
        assert r.returncode == 2 and 'xvfb_reap_pidfile' in r.stderr, (r.returncode, r.stdout, r.stderr)
        assert r.stdout == '' and fake_app_pids(env['FAKE_APP']) == [] and xvfb_pids(disp) == []
        assert list(tmp_path.glob('settle-xvfb.*')) == []
    finally:
        kill_app(env['FAKE_APP'])
        kill_xvfb(disp)


def code_lines(text):
    return [l for l in text.splitlines() if not l.lstrip().startswith('#')]


def last_exit_trap(text):
    """脚本里最后挂的那个 EXIT trap（后挂的会把先挂的顶掉，所以只有最后一个算数）。"""
    traps = [l for l in code_lines(text) if re.search(r"\btrap\b.*\bEXIT\b", re.sub(r'\s+#.*$', '', l))]     # 只看代码，不看行尾注释
    assert traps
    return traps[-1]


def test_every_caller_of_the_launcher_now_handles_the_xvfb():
    """五处调用方的写法。行为由上面和下面几条测试守着，这里钉住：
    调启动器那一行带 XVFB_PIDFILE；库 source 进来、并且确认函数在；用固定路径的 pidfile 时调之前先删掉上一次留下的；
    清 Xvfb 的必须是最后挂的那个 EXIT trap（后挂的会顶掉先挂的），它直接清，或者调一个里面有 xvfb_reap_pidfile 的函数，记的是同一个文件。"""
    for rel in CALLERS:
        text = (REPO / rel).read_text(encoding='utf-8')
        lines = text.splitlines()
        code = code_lines(text)
        launch = [i for i, l in enumerate(lines) if 'gui-up.sh" ' in l and not l.lstrip().startswith('#')]
        assert launch, rel
        for i in launch:
            assert 'XVFB_PIDFILE=' in lines[i], (rel, lines[i][:160])
        pids = set(re.findall(r'XVFB_PIDFILE="([^ "&|;]+)"', text))
        assert pids, rel
        for tok in pids:
            name = tok.split('/')[0].lstrip('$')
            made_with_mktemp = '$' in tok and any(re.search(r'(^|[^A-Za-z_0-9])%s=' % name, l) and 'mktemp' in l for l in code)
            deleted_before = any(j < launch[0] and re.search(r'rm -f ("?)%s\b' % re.escape(tok), lines[j]) for j in range(len(lines)))
            assert made_with_mktemp or deleted_before, (rel, tok, 'pidfile 不是一次性的：调启动器之前要先删掉上一次留下的')
        assert re.search(r'^\s*\. "\$REPO/scripts/lib/xvfb\.sh"', text, re.M), (rel, '要 source 库')
        guards = [l for l in code if 'declare -F xvfb_reap_pidfile' in l]
        assert len(guards) == 1, (rel, guards, 'source 之后要确认函数在，而且只确认一次')
        # 确认不在就退出 2（判定库版走 v_refuse 2）。把「退出 2」拆掉这条也要红（整改复查 N5：以前只看有没有 declare -F 这几个字，
        # 复查者把 exit 2 改成 true，这里照样通过）
        assert re.search(r'^\s*\. "\$REPO/scripts/lib/xvfb\.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null \|\| (?:\{ .*exit 2;? \}|v_refuse 2 )', guards[0]), (rel, guards[0])
        last = last_exit_trap(text)
        if 'xvfb_reap_pidfile ' in last:
            body = last
        else:
            names = [n for n in re.findall(r'[A-Za-z_][A-Za-z_0-9]*', last) if re.search(r'^%s\(\) \{' % n, text, re.M)]
            assert names, (rel, last, '最后挂的 EXIT trap 既不直接清 Xvfb，也不是脚本里定义了的一个函数')
            body = '\n'.join(bash_function(text, n) for n in names)
        calls = [l for l in body.splitlines() if 'xvfb_reap_pidfile ' in l]
        assert calls, (rel, last, '最后挂的 EXIT trap 不清 Xvfb')
        for l in calls:
            assert any(p in l or p.replace('$', DOLLAR + '{') in l for p in pids), (rel, l[:160], pids)      # 写成变量的也要是同一个文件
        assert not re.search(r'bot-reap', text), (rel, '清 Xvfb 只走库函数，不自己调 bot-reap')


# 取不到库函数时什么都还没起就退出 2：四份能在起任何东西之前走到那一行的判据，整份跑一遍（安顿脚本的在上面；判定库版那份离开
# scripts/lib/verdict.sh 走不到那一行：它那一行守卫由下面单独一条测试抽出来跑）
GUARD_RUNS = pytest.mark.parametrize('rel, make_args', [
    (ACCEPT, lambda tmp, disp: []),
    (IDLE, lambda tmp, disp: [tmp, tmp, disp, '9447', tmp / 'shots']),
    (FOOT, lambda tmp, disp: [tmp, tmp, tmp / 'shots', 'File & shell'])
    ], ids=['accept', 'idle-look', 'ui-footprint'])
# （证据目录里那份 fault-injection-check.sh 是原样留着的历史脚本：仓库位置按它自己所在的目录算，不看 HIVEBOT_REPO，这条走不到守卫那一行）


@GUARD_RUNS
def test_the_callers_refuse_to_start_when_the_library_has_no_such_function(tmp_path, rel, make_args):
    """整改复查 N5：这一条以前只有写法检查。库文件在、里面没有这个函数：什么都还没起就退出 2，话说在 stderr 上。"""
    need_reap_allowed()
    bad = tmp_path / 'badrepo/scripts/lib'
    bad.mkdir(parents=True)
    (bad / 'xvfb.sh').write_text('# 文件在，但是空的\n', encoding='utf-8')
    # 界面核对有两道库守卫（第 37 轮加了 page-wait.sh）：这里被测的只有 xvfb.sh，别的库原样给它，否则先撞上另一道守卫
    if rel == FOOT:
        shutil.copy(REPO / 'scripts/lib/page-wait.sh', bad / 'page-wait.sh')
    disp = unique_display()
    env = {'PATH': os.environ['PATH'], 'HIVEBOT_REPO': str(tmp_path / 'badrepo'), 'ACCEPT_APPIMAGE': __file__, 'ACCEPT_SQUASHFS_ROOT': str(REPO), 'ACCEPT_DIR': str(tmp_path / 'acc')}
    r = subprocess.run(['bash', str(REPO / rel), *[str(a) for a in make_args(tmp_path, disp)]], env=env, capture_output=True, text=True, timeout=60)
    try:
        assert r.returncode == 2 and 'xvfb_reap_pidfile' in r.stderr, (r.returncode, r.stdout, r.stderr)
        assert xvfb_pids(disp) == [] and not (tmp_path / 'acc').exists() and not list(tmp_path.rglob('*.pid')), ('说什么都没起，却起了东西', r.stdout, r.stderr)
    finally:
        kill_xvfb(disp)


# 把收尾写成一个函数、EXIT trap 调它的三份判据：抽出来的函数、要配的桩、收尾函数的名字、变量
# 空闲观感那份的 app_count 数的是本用户全部 DS-Bot 主进程（机器上另有 DS-Bot 在跑时它不为 0）：台子里换成只数替身的（整改复查 N11）。
# 界面核对、故障注入两份用的是脚本自己的 my_pids（按进程环境里的 DS_BOT_HOME 认「自己起的」），原样抽出来跑。
COUNT_STAND_IN = 'app_count() { pgrep -u "$(id -u)" -f "^${FAKE_APP}( |$)" 2>/dev/null | wc -l; }'
IDLE_FUNCS = (['cleanup', 'row'], ['engines() { echo 0; }', COUNT_STAND_IN], 'cleanup')
FOOT_FUNCS = (['cleanup', 'my_pids'], [], 'cleanup')
FI_FUNCS = ['PROBE', 'app_count', 'my_pids', 'close_app', 'proxy_stop', 'launch', 'on_exit']
IDLE_ENV = lambda s: dict(HERE=str(s.here), CDP='9447', DISP=s.disp, REPO=str(REPO), SHOTS=str(s.shots), H=str(s.home), TRIAL=str(s.work), APP_V='0.4.7', DONE=0, FAILS=0, PF=str(s.shots / 'xvfb.pid'))
FOOT_ENV = lambda s: dict(HERE=str(s.here), PORT='9444', DISP=s.disp, REPO=str(REPO), XVF=str(s.shots / 'xvfb.pid'), XYERR=str(s.work / 'xyerr'), TRIAL=str(s.work), H=str(s.home), SHOTS=str(s.shots), PF=str(s.shots / 'xvfb.pid'))
CLEANUPS = [(IDLE, *IDLE_FUNCS, IDLE_ENV), (FOOT, *FOOT_FUNCS, FOOT_ENV)]
FI_ENV = lambda s: dict(HERE=str(s.here), CDP='9445', T=str(s.t), CTL=str(s.t / 'fi-proxy.ctl'), DISP=s.disp, REPO=str(REPO), XVF=str(s.t / 'fi-xvfb.pid'), H=str(s.home), PF=str(s.t / 'fi-xvfb.pid'))

# 假的 node：记下每次调用；被当成 close-browser.mjs（浏览器级的 Browser.close，不看有没有团队窗口页）调用时，替身应用就退出——像真的那样。
# 被当成探针、最后一个参数是 close 时也关替身；FAKE_NO_TEAM_PAGE 不空时像真的探针那样找不到团队窗口页（只开了壳窗口）：说 ERR no page、退出 3，什么都关不掉
FAKE_NODE = '#!/usr/bin/env bash\n' \
            'echo "$*" >> "$FAKE_NODE_LOG"\n' \
            'case "$1" in *close-browser.mjs) kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null ;; esac\n' \
            'for a in "$@"; do last="$a"; done\n' \
            'if [ "$last" = close ]; then if [ -n "$FAKE_NO_TEAM_PAGE" ]; then echo "ERR no page"; exit 3; fi; kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null; fi\n' \
            'exit 0\n'
# 调启动器之后先等替身把进程号写下来（真的启动器要等到团队窗口页才返回，这个是立刻返回）
WAIT_APP = 'for _ in $(seq 1 100); do [ -s "$FAKE_PIDFILE" ] && break; sleep 0.1; done'
# 假的启动器：像真的那样起一个替身应用（环境里带着这个 home 的 DS_BOT_HOME）。FAKE_LAUNCHER_FAIL=1 时什么都不起、退出 4（像「没等到团队窗口页」）
# FAKE_LAUNCHER_HANG=<秒>：起了应用之后先等这么多秒再返回（像真的启动器：应用一起来就在了，团队窗口页最多再等 60 秒）
FAKE_LAUNCHER = ('#!/usr/bin/env bash\n'
                 '[ -z "${FAKE_LAUNCHER_FAIL:-}" ] || { echo "gui-up.sh：没等到团队窗口页（退出码 4）" >&2; exit 4; }\n'
                 'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
                 '[ -z "${FAKE_LAUNCHER_HANG:-}" ] || sleep "$FAKE_LAUNCHER_HANG"\n'
                 'echo "page: Chief — DS Bot http://127.0.0.1:1/"\n')


def trap_lines(rel):
    """脚本里的 trap 行，原样、按先后（后挂的会把先挂的顶掉，所以先后要对）。"""
    ls = [l for l in (REPO / rel).read_text(encoding='utf-8').splitlines() if l.startswith('trap ')]
    assert ls, rel
    return ls


def launcher_line_and_next(rel, prefix):
    """脚本里调启动器的那一行，和它后面第一行不是注释、不是空行的代码。"""
    ls = (REPO / rel).read_text(encoding='utf-8').splitlines()
    a = [i for i, l in enumerate(ls) if l.startswith(prefix)]
    assert len(a) == 1, (rel, prefix[:50], a)
    b = next(k for k in range(a[0] + 1, len(ls)) if ls[k].strip() and not ls[k].lstrip().startswith('#'))
    return ls[a[0]], ls[b]


class Stage:
    """一次收尾演练的台子：显示号上一个真的 Xvfb（工作目录在仓库根，像启动器起的那样）；按需要再起替身应用、替身转发。"""

    def __init__(self, tmp_path):
        self.tmp = tmp_path
        self.work = tmp_path / 'w'
        self.shots, self.t, self.here, self.home = self.work / 'shots', self.work / 't', self.work / 'here', self.work / 'home-fresh'
        for d in (self.shots, self.t, self.here, self.home):
            d.mkdir(parents=True)
        self.disp = unique_display()
        self.xvfb = start_xvfb(self.disp, REPO)
        self.app = str(tmp_path / 'x' / 'squashfs-root' / 'dsbot')
        self.standin_pidfile = tmp_path / 'standin.pid'
        self.app_proc = self.proxy_proc = None

    def start_app(self, home=None):
        """替身应用。home 给了，它的进程环境里就带着这个 home 的 DS_BOT_HOME（启动器就是这么起应用的：判据靠它认「自己起的」）；不给就是别的 home 的。"""
        env = {'PATH': os.environ['PATH'], 'FAKE_APP': self.app, 'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(self.standin_pidfile)}
        if home is not None:
            env['DS_BOT_HOME'] = str(home / '.ds-bot')
        self.app_proc = subprocess.Popen(['bash', '-c', 'exec -a "$FAKE_APP" bash -c "$STAND_IN"'], stdout=DEVNULL, stderr=DEVNULL, start_new_session=True, env=env)
        assert wait_for(lambda: self.standin_pidfile.exists() and fake_app_pids(self.app)), '替身应用没起来'

    def start_proxy(self, mine=True):
        """替身转发：状态写在控制文件里，写到 quit 它就退（和真的一样）。mine=True：控制文件和 pid 文件都在这份判据自己的位置
        （$T/fi-proxy.ctl、$T/fi-proxy.pid）；mine=False：放在别处——「别人的转发」，判据的收尾不该碰它。"""
        ctl = self.t / 'fi-proxy.ctl' if mine else self.work / 'someone-else.ctl'
        pidf = self.t / 'fi-proxy.pid' if mine else self.work / 'someone-else.pid'
        self.proxy_ctl, self.proxy_pidfile = ctl, pidf
        self.proxy_proc = subprocess.Popen(['bash', '-c', 'while [ "$(cat "$CTL" 2>/dev/null)" != quit ]; do sleep 0.2; done'],
                                           stdout=DEVNULL, stderr=DEVNULL, start_new_session=True, env={'PATH': os.environ['PATH'], 'CTL': str(ctl)})
        pidf.write_text('%d\n' % self.proxy_proc.pid, encoding='utf-8')

    def app_gone(self):
        return wait_for(lambda: fake_app_pids(self.app) == [])

    def proxy_gone(self):
        return wait_for(lambda: self.proxy_proc.poll() is not None)

    def prepare(self, funcs, stubs, body, env, launcher, fail, hang):
        """搭台子：假的 node（记调用、按调用关替身）、假的启动器、抽出函数 + body 的脚本。返回 (脚本路径, 环境, node 的记录文件)。"""
        bindir = self.work / 'bin'
        bindir.mkdir(exist_ok=True)
        (bindir / 'node').write_text(FAKE_NODE, encoding='utf-8')
        (bindir / 'node').chmod(0o755)
        log = self.work / ('node-%s.log' % unique_display().lstrip(':'))
        log.write_text('', encoding='utf-8')
        sh = self.work / ('harness-%s.sh' % log.stem)
        sh.write_text('set -u\n' + '\n'.join(stubs) + '\n. "$REAL_REPO/scripts/lib/xvfb.sh"\n' + ''.join(bash_function((REPO / rel).read_text(encoding='utf-8'), f) for rel, f in funcs)
                      + body + '\n', encoding='utf-8')
        if launcher:
            (self.here / 'gui-up.sh').write_text(FAKE_LAUNCHER, encoding='utf-8')
            (self.here / 'gui-up.sh').chmod(0o755)
        e = {'PATH': str(bindir) + ':' + os.environ['PATH'], 'REAL_REPO': str(REPO), 'FAKE_NODE_LOG': str(log), 'FAKE_PIDFILE': str(self.standin_pidfile),
             'FAKE_APP': self.app, 'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(self.standin_pidfile), 'FAKE_LAUNCHER_FAIL': '1' if fail else '',
             'FAKE_LAUNCHER_HANG': str(hang or '')}
        e.update({k: str(v) for k, v in env.items()})
        pathlib.Path(env['PF']).write_text('%d\n' % self.xvfb, encoding='utf-8')      # 启动器起了 Xvfb 之后留下的记录
        return sh, e, log

    def run(self, funcs, stubs, body, env, launcher=False, fail=False, hang=0):
        """把脚本里的函数原样抽出来，配上变量、替身和一段要执行的代码（body：脚本里的 trap 行、调启动器那一行……），跑完一次。
        launcher=True 时在 HERE 下放一份假的启动器（替身应用由它起）。返回 (结果, 假 node 被调用的记录)。"""
        sh, e, log = self.prepare(funcs, stubs, body, env, launcher, fail, hang)
        r = subprocess.run(['bash', str(sh)], env=e, capture_output=True, text=True, timeout=180)
        return r, log.read_text(encoding='utf-8').splitlines()

    def start(self, funcs, stubs, body, env, launcher=False, fail=False, hang=0):
        """和 run 一样的台子，但不等它跑完：返回进程（自成进程组，可以给整组发信号——像 Ctrl-C）。"""
        sh, e, log = self.prepare(funcs, stubs, body, env, launcher, fail, hang)
        return subprocess.Popen(['bash', str(sh)], env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)

    def close(self):
        if self.proxy_proc is not None and self.proxy_proc.poll() is None:
            self.proxy_proc.kill()
            self.proxy_proc.wait()
        for p in fake_app_pids(self.app):      # 被打断的用例里替身是假启动器起的（另一个会话），按名字再清一遍
            os.kill(p, signal.SIGKILL)
        kill_app(self.app)
        kill_xvfb(self.disp)


def closes(calls):
    return [c for c in calls if 'close-browser.mjs' in c or c.endswith(' close')]


@pytest.mark.parametrize('rel, funcs, stubs, name, make_env', CLEANUPS, ids=['idle-look', 'ui-footprint'])
def test_the_exit_cleanup_closes_the_app_and_reaps_the_xvfb_when_the_script_is_cut_short(tmp_path, rel, funcs, stubs, name, make_env):
    """判据中途被打断（没跑到结尾，EXIT trap 调到收尾）：先关掉它起的应用，再清它起的 Xvfb。
    只读审查指出这两份以前只清 Xvfb、不关应用（应用是 setsid 起的，收不到终端的信号）。这里直接调收尾函数；
    「启动器还没返回时被打断」由下面两条测试守着。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        env = make_env(s)
        s.start_app(home=s.home)
        if rel == FOOT:
            pathlib.Path(env['XYERR']).write_text('', encoding='utf-8')      # 读下拉那一项时留下的临时文件
        r, calls = s.run([(rel, f) for f in funcs], stubs, name + '\necho "rc=$?"\n', env)
        assert s.app_gone(), ('收尾没关应用', r.stdout, r.stderr, calls)
        assert xvfb_pids(s.disp) == [], '收尾没清 Xvfb'
        assert len(closes(calls)) == 1, ('关应用那一步要走一次', calls)
        if rel == IDLE:
            assert r.returncode == 2 and 'RESULT: ABORTED' in r.stdout, (r.returncode, r.stdout, r.stderr)    # 没跑完：照旧按 ABORTED 退出
            assert 'after-close: app=0 engines=0 lock=0' in r.stdout, r.stdout
        else:
            assert r.returncode == 0 and r.stdout.strip() == 'rc=0', (r.returncode, r.stdout, r.stderr)
            assert not pathlib.Path(env['XYERR']).exists(), '临时文件没删'
    finally:
        s.close()


@pytest.mark.parametrize('rel, funcs, stubs, name, make_env', CLEANUPS, ids=['idle-look', 'ui-footprint'])
def test_the_exit_cleanup_does_not_close_anything_twice_after_a_normal_end(tmp_path, rel, funcs, stubs, name, make_env):
    """正常收尾之后（应用已经关了）：EXIT trap 只清 Xvfb，不再去关一次。界面核对那份看这个 home 上还有没有自己的应用；空闲观感那份自己记 DONE。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        env = make_env(s)
        if rel == IDLE:
            env['DONE'] = 1      # 空闲观感：打 PASS 之后它的收尾不再说 close-browser
        r, calls = s.run([(rel, f) for f in funcs], stubs, name + '\necho "rc=$?"\n', env)
        assert xvfb_pids(s.disp) == [], '收尾没清 Xvfb'
        # 空闲观感那份照旧向（已经关掉的）调试口说一次 close-browser：端口已经没人听，什么也不会发生；界面核对那份不多这一次
        assert len(closes(calls)) == (1 if rel == IDLE else 0), ('应用已经关了，又去关了一次', calls)
        assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        if rel == IDLE:
            assert 'RESULT: PASS' in r.stdout, r.stdout
    finally:
        s.close()


def foot_body(s, tail, fail=False, hang=0, start=False):
    """界面核对那份从挂 trap 到调启动器的这一段，原样：两行 trap（先挂收尾、再挂被打断时退出 143）、调启动器那一行，再接 tail。
    启动器没起来界面时脚本在调启动器那一行里就退出了（|| { …; exit 1; }），tail 走不到。start=True 时不等它跑完，返回进程。"""
    launch, _ = launcher_line_and_next(FOOT, 'XVFB_PIDFILE="$XVF" bash "$HERE/gui-up.sh"')
    before = trap_lines(FOOT)
    assert len(before) == 2 and before[0].startswith('trap cleanup EXIT') and 'exit 143' in before[1], before      # 收尾在调启动器之前就挂着；被打断时退出 143
    body = '\n'.join(before + [launch, tail]) + '\n'
    if start:
        return s.start([(FOOT, f) for f in FOOT_FUNCS[0]], FOOT_FUNCS[1], body, FOOT_ENV(s), launcher=True, hang=hang)
    r, calls = s.run([(FOOT, f) for f in FOOT_FUNCS[0]], FOOT_FUNCS[1], body, FOOT_ENV(s), launcher=True, fail=fail)
    return r, calls, FOOT_ENV(s)


def fi_body(s, tail, hang=0, start=False, team_page=True):
    """故障注入那份：两行 trap 原样，再接 tail（launch 是脚本自己的函数，替身应用由假启动器起）。start=True 时不等它跑完，返回进程。
    team_page=False：团队窗口页还没有（启动器就是等它才返回的）——假的探针这时关不掉应用，只有浏览器级的 close-browser.mjs 关得掉。"""
    traps = trap_lines(FI)
    assert len(traps) == 2 and traps[0].startswith('trap on_exit EXIT') and 'exit 143' in traps[1], traps      # 收尾从调启动器之前就挂着；被打断时退出 143
    body = '\n'.join(traps + [tail]) + '\n'
    env = dict(FI_ENV(s), FAKE_NO_TEAM_PAGE='' if team_page else '1')
    if start:
        return s.start([(FI, f) for f in FI_FUNCS], [], body, env, launcher=True, hang=hang)
    r, calls = s.run([(FI, f) for f in FI_FUNCS], [], body, env, launcher=True)
    return r, calls


SIGNALS = ['sigint-to-the-group', 'sigterm-to-the-script-only']


def interrupt(p, how):
    """Ctrl-C 是给整个前台进程组发 SIGINT（启动器也收得到）；kill <脚本的进程号> 只给脚本自己发 SIGTERM（启动器收不到，
    bash 要等它返回才处理这个信号）。两种都算「被打断」。"""
    if how == 'sigint-to-the-group':
        os.killpg(p.pid, signal.SIGINT)
    else:
        p.send_signal(signal.SIGTERM)


def finish_interrupted(p, secs=60):
    """被打断的脚本自己收尾（关应用最多等十几秒）；过了 secs 秒还没退就杀掉整组，别留在机器上。"""
    try:
        return p.communicate(timeout=secs)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        return p.communicate()


def came_up(s):
    """替身应用起来过（它把自己的进程号写下来了；跑完之后它多半已经退了，所以不看它还在不在）。"""
    return s.standin_pidfile.exists() and s.standin_pidfile.read_text(encoding='utf-8').strip() != ''


def stand_in_alive(s):
    return came_up(s) and fake_app_pids(s.app) != []


@pytest.mark.parametrize('how', SIGNALS)
def test_the_ui_footprint_check_closes_its_app_when_it_is_cut_short_while_the_launcher_is_still_waiting(tmp_path, how):
    """启动器要等团队窗口页、最多 60 秒，这期间应用已经起来了（setsid 起的，收不到终端的信号）。这期间被打断也要先关掉自己起的应用，
    再清 Xvfb，退出 143。整改复查 N1：第二版把关应用的收尾放在「启动器返回之后」才挂，这个窗口里应用留着（复查者用实验证实）。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    p = None
    try:
        p = foot_body(s, 'echo "launcher returned"', hang=6, start=True)
        assert wait_for(lambda: stand_in_alive(s), 30), '替身应用没起来，没法打断'
        interrupt(p, how)
        out, err = finish_interrupted(p)
        assert p.returncode == 143 and 'launcher returned' not in out, (how, p.returncode, out, err)
        assert s.app_gone() and xvfb_pids(s.disp) == [], (how, '被打断之后应用或 Xvfb 还在', out, err)
    finally:
        if p is not None and p.poll() is None:
            finish_interrupted(p)
        s.close()


def test_the_ui_footprint_check_closes_its_app_when_it_is_cut_short_after_the_gui_came_up(tmp_path):
    """界面三处核对：启动器返回、界面起来了之后被打断（给脚本自己发 SIGTERM）——先关应用，再清 Xvfb，退出 143。
    第一版用 UP=1 记「起来了」，标志是在测试没走到的地方置的，删掉它没有测试变红（变异 N13、N17 存活）。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        r, calls, env = foot_body(s, WAIT_APP + '; kill -TERM $$')
        assert r.returncode == 143, (r.returncode, r.stdout, r.stderr)
        assert came_up(s), '替身应用没起来过'
        assert s.app_gone() and xvfb_pids(s.disp) == [], ('被打断之后应用或 Xvfb 还在', r.stdout, r.stderr, calls)
        assert len(closes(calls)) == 1, calls
    finally:
        s.close()


def test_the_ui_footprint_check_closes_its_app_once_when_it_runs_to_the_end(tmp_path):
    """界面三处核对走完：结尾那次 close-browser 之后应用已经退了，EXIT trap 不再关一次。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        final = next(l for l in (REPO / FOOT).read_text(encoding='utf-8').splitlines() if l.startswith('node "$HERE/close-browser.mjs" $PORT'))
        final = final.split('; sleep')[0]          # 只去掉等应用退出的那 4 秒
        r, calls, env = foot_body(s, WAIT_APP + '\n' + final + '\nexit 0')
        assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert s.app_gone() and xvfb_pids(s.disp) == [], ('应用或 Xvfb 还在', r.stdout, r.stderr, calls)
        assert len(closes(calls)) == 1, ('应用已经关了，又去关了一次', calls)
    finally:
        s.close()


def test_the_ui_footprint_check_reaps_the_xvfb_when_the_gui_never_came_up(tmp_path):
    """启动器没起来界面（退出码 4）：脚本退出 1。启动器自己把它起的应用关掉了，这里没有这个 home 的应用可关——只清 Xvfb。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        r, calls, env = foot_body(s, '', fail=True)
        assert r.returncode == 1 and 'R0 FAIL' in r.stdout, (r.returncode, r.stdout, r.stderr)
        assert fake_app_pids(s.app) == [] and xvfb_pids(s.disp) == [], ('没起界面也留下了东西', calls)
        assert closes(calls) == [], calls
    finally:
        s.close()


def test_the_ui_footprint_check_does_not_close_an_app_that_is_not_its_own(tmp_path):
    """启动器失败那条路上，端口上可能是别的 home 的应用：收尾只认这个 home 的应用（进程环境里的 DS_BOT_HOME），别人的不碰。
    这里摆一个别的 home 的应用（没有这个 home 的 DS_BOT_HOME），让启动器失败，看收尾动不动它。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_app()          # 没有 DS_BOT_HOME：不是这个脚本起的
        r, calls, env = foot_body(s, '', fail=True)
        assert r.returncode == 1 and 'R0 FAIL' in r.stdout, (r.returncode, r.stdout, r.stderr)
        assert fake_app_pids(s.app), '别人的应用被动了'
        assert closes(calls) == [] and xvfb_pids(s.disp) == [], ('不该关别人的应用；Xvfb 要清', calls)
    finally:
        s.close()


@pytest.mark.parametrize('how', SIGNALS)
def test_the_fault_injection_check_closes_its_app_and_stops_its_proxy_when_it_is_cut_short_while_the_launcher_is_still_waiting(tmp_path, how):
    """故障注入：第一次启动器还在等团队窗口页时被打断——先关掉自己起的应用、停掉自己的转发，再清 Xvfb，退出 143（整改复查 N1）。
    这时团队窗口页还没有：探针的 close 找不到那一页（第二次整改复查第 1 条），收尾要换浏览器级的那条路才关得掉。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    p = None
    try:
        s.start_proxy()
        p = fi_body(s, 'launch "$T/no-such.env" gui-g0; echo "launcher returned"', hang=6, start=True, team_page=False)
        assert wait_for(lambda: stand_in_alive(s), 30), '替身应用没起来，没法打断'
        interrupt(p, how)
        out, err = finish_interrupted(p)
        assert p.returncode == 143 and 'launcher returned' not in out, (how, p.returncode, out, err)
        assert s.app_gone(), (how, '被打断之后应用还活着', out, err)
        assert s.proxy_gone() and not (s.t / 'fi-proxy.pid').exists(), (how, '被打断之后转发还在', out, err)
        assert xvfb_pids(s.disp) == [], '被打断之后 Xvfb 还在'
    finally:
        if p is not None and p.poll() is None:
            finish_interrupted(p)
        s.close()


def test_the_fault_injection_check_closes_its_app_before_the_team_window_page_exists(tmp_path):
    """故障注入的 close_app：团队窗口页还没有的时候（只开了壳窗口），探针的 close 说 ERR no page、什么都关不掉——要改走浏览器级的
    close-browser.mjs（界面核对那份收尾用的就是它）。页面在的时候还是只走探针那一条路，不重复关。以前假 node 一被调就关替身，这条路从来没被执行过。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_app(home=s.home)
        r, calls = s.run([(FI, 'PROBE'), (FI, 'my_pids'), (FI, 'close_app')], [], 'close_app\n', dict(FI_ENV(s), FAKE_NO_TEAM_PAGE='1'))
        assert r.returncode == 0, (r.stdout, r.stderr)
        assert s.app_gone(), ('团队窗口页还没有时应用没关掉', r.stdout, r.stderr, calls)
        probe = [i for i, c in enumerate(calls) if c.endswith(' close')]
        browser = [i for i, c in enumerate(calls) if 'close-browser.mjs' in c]
        assert probe and browser and probe[0] < browser[0], ('要先走探针，关不掉再走浏览器级的', calls)
        s.start_app(home=s.home)
        r, calls = s.run([(FI, 'PROBE'), (FI, 'my_pids'), (FI, 'close_app')], [], 'close_app\n', FI_ENV(s))
        assert r.returncode == 0 and s.app_gone(), (r.stdout, r.stderr, calls)
        assert len(closes(calls)) == 1 and calls[0].endswith(' close'), ('页面在的时候只走探针那一条路', calls)
    finally:
        s.close()


def test_the_fault_injection_check_closes_its_app_and_stops_its_proxy_when_it_is_cut_short(tmp_path):
    """故障注入：界面起来了、转发在跑，这时被打断——先关应用、停转发，再清 Xvfb，退出 143。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_proxy()
        r, calls = fi_body(s, 'launch "$T/no-such.env" gui-g0; ' + WAIT_APP + '; kill -TERM $$')
        assert came_up(s), '替身应用没起来过'
        assert r.returncode == 143, (r.returncode, r.stdout, r.stderr)
        assert s.app_gone(), ('被打断之后应用还活着', r.stdout, r.stderr, calls)
        assert s.proxy_gone() and not (s.t / 'fi-proxy.pid').exists(), ('被打断之后转发还在', r.stdout, r.stderr)
        assert xvfb_pids(s.disp) == [], '被打断之后 Xvfb 还在'
        assert len(closes(calls)) == 1, calls
    finally:
        s.close()


def test_the_fault_injection_check_leaves_someone_elses_app_and_proxy_alone(tmp_path):
    """故障注入那份的开头：「已经有一个 DS-Bot 在跑」时退出 1，那时候它自己什么都没起——收尾不能去关别人的应用、停别人的转发。
    别人的应用是别的 home 的（DS_BOT_HOME 不是这个 home），别人的转发记在别处。自己记下的 Xvfb 照清。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_app()
        s.start_proxy(mine=False)
        r, calls = fi_body(s, 'echo "RESULT: FAIL (1)"; exit 1')
        assert r.returncode == 1 and 'RESULT: FAIL (1)' in r.stdout, (r.returncode, r.stdout, r.stderr)
        assert fake_app_pids(s.app) and s.proxy_proc.poll() is None and s.proxy_pidfile.exists(), '别人的应用或转发被动了'
        assert closes(calls) == [] and xvfb_pids(s.disp) == [], ('不该关应用；Xvfb 要清', calls)
    finally:
        s.close()


def test_the_fault_injection_check_does_not_close_anything_twice_after_a_normal_end(tmp_path):
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_proxy()
        r, calls = fi_body(s, 'launch "$T/no-such.env" gui-g0; ' + WAIT_APP + '; close_app; proxy_stop; echo "RESULT: PASS"; exit 0')
        assert r.returncode == 0 and 'RESULT: PASS' in r.stdout and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        assert s.app_gone() and xvfb_pids(s.disp) == [], ('应用或 Xvfb 还在', r.stdout, r.stderr)
        assert len(closes(calls)) == 1, ('应用已经关了，又去关了一次', calls)
    finally:
        s.close()


def test_the_verdict_library_fault_injection_script_reaps_the_same_way_as_the_others():
    """scripts/fault-injection.sh 以前自己写了另一套（按前缀认、清不掉不出声）：现在也走库函数。"""
    text = (REPO / 'scripts/fault-injection.sh').read_text(encoding='utf-8')
    code = [l for l in text.splitlines() if not l.lstrip().startswith('#')]
    assert any('declare -F xvfb_reap_pidfile >/dev/null' in l for l in code), 'source 之后要确认函数在'
    assert 'xvfb_reap_pidfile "$XVFB_PIDFILE" "$DISP" "$REPO"' in text
    assert 'bot-reap' not in text
    # 它自己起 Xvfb 的那一处（不经过启动器）也要在仓库根目录下起：scripts/bot-reap 只清工作目录（或命令行）在它白名单里的进程
    # （整改复查 N6：只读审查 A4 的改法只覆盖了启动器那三份）
    assert re.search(r'^\(cd "\$REPO" && setsid nohup Xvfb "\$DISP"', text, re.M), '起 Xvfb 之前要先 cd 到仓库根'


def test_the_library_verdict_fault_injection_refuses_to_start_when_the_library_has_no_such_function(tmp_path):
    """整改复查 N5 的残留（第二次整改复查第 2 条）：scripts/fault-injection.sh 那一行守卫（v_refuse 2）不在上面那条写法检查里，把退出 2 改成 true 没有测试变红。
    把那一行原样抽出来跑：库文件在、里面没有这个函数 → 退出 2、话里带函数名；库是真的 → 接着往下走。"""
    line = [l for l in (REPO / 'scripts/fault-injection.sh').read_text(encoding='utf-8').splitlines() if 'declare -F xvfb_reap_pidfile' in l]
    assert len(line) == 1 and 'v_refuse 2' in line[0], line
    bad = tmp_path / 'badrepo/scripts/lib'
    bad.mkdir(parents=True)
    (bad / 'xvfb.sh').write_text('# 文件在，但是空的\n', encoding='utf-8')
    sh = tmp_path / 'guard.sh'
    sh.write_text('set -u\nv_refuse() { echo "refused ($1): $2"; exit "$1"; }\nREPO="$1"\n' + line[0] + '\necho "went on"\n', encoding='utf-8')
    r = subprocess.run(['bash', str(sh), str(tmp_path / 'badrepo')], capture_output=True, text=True, timeout=30)
    assert r.returncode == 2 and 'xvfb_reap_pidfile' in r.stdout and 'went on' not in r.stdout, (r.returncode, r.stdout, r.stderr)
    r = subprocess.run(['bash', str(sh), str(REPO)], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and 'went on' in r.stdout, (r.returncode, r.stdout, r.stderr)


def test_the_launcher_starts_its_xvfb_from_inside_the_checkout():
    """scripts/bot-reap 只清工作目录（或命令行）落在它白名单里的进程。启动器以前在调用方当时所在的目录里起 Xvfb，
    调用方从白名单之外的目录调它，收尾时就清不掉（只读审查 A4）。现在启动器先 cd 到仓库根再起。行为在 wait_window_test.py 里测。"""
    for rel in LAUNCHERS:
        text = (REPO / rel).read_text(encoding='utf-8')
        lines = text.splitlines()
        start = [i for i, l in enumerate(lines) if l.startswith('  setsid nohup Xvfb "$DISP"')]
        cd = [i for i, l in enumerate(lines) if l == 'cd "$REPO"']
        assert len(start) == 1 and len(cd) == 1 and cd[0] < start[0], (rel, start, cd)
        assert 'Xvfb 留着不关（别的判据接着用这个显示号）' not in text, (rel, '头注释还写着 Xvfb 留着不关')


def test_the_checklists_last_line_counts_the_display_and_fails_when_one_is_left_behind():
    text = (REPO / ACCEPT).read_text(encoding='utf-8')
    last = [l for l in text.splitlines() if l.startswith('echo "结束时')]
    assert len(last) == 1 and 'Xvfb' in last[0], last
    assert re.search(r'^\[ "\$FAIL_N" = 0 \] && \[ "\$X1" -le "\$X0" \]', text, re.M), '跑完多出 Xvfb 时退出码要是 1'
    assert re.search(r'^X0=\$\(xvfb_n\)', text, re.M), '起跑时要先数一遍'


def accept_tail():
    """清单的结尾：从「X1=$(xvfb_n)」到文件末尾，原样。"""
    lines = (REPO / ACCEPT).read_text(encoding='utf-8').splitlines()
    a = [i for i, l in enumerate(lines) if l.startswith('X1=$(xvfb_n)')]
    assert len(a) == 1, a
    return '\n'.join(lines[a[0]:]) + '\n'


@pytest.mark.parametrize('before, after, failed, want_rc, want_note',
                         [(0, 0, 0, 0, False), (0, 1, 0, 1, True), (2, 1, 0, 0, False), (0, 0, 1, 1, False)],
                         ids=['clean', 'one-left-behind', 'fewer-than-before', 'a-step-disagreed'])
def test_the_checklist_fails_when_an_xvfb_is_left_behind(tmp_path, before, after, failed, want_rc, want_note):
    """清单的结尾配一个假的读数跑一遍：跑完多出 Xvfb 就退出 1；「注意」那一行在「结束时」前面（读汇总的脚本取最后两行，形状不变）；
    比起跑时少不算错；有一步不一致照旧退出 1。只读审查指出这条路径以前只有静态检查，把读数换成恒 0 也没有测试变红。"""
    (tmp_path / 'tail.sh').write_text(accept_tail(), encoding='utf-8')
    (tmp_path / 'now').write_text(str(after), encoding='utf-8')
    # 假的读数从文件里拿：顶层脚本里不带参数调函数，函数看不到脚本自己的位置参数（$2 是空的）
    sh = ('NOW="$2"; xvfb_n() { cat "$NOW"; }; count() { echo "app=0 engines=0"; }; X0="$3"; PASS_N=13; FAIL_N="$4"; DISP=:96; SUMMARY="$5/summary.txt"; '
          ': > "$SUMMARY"; . "$1"; echo "rc=$?"')
    r = subprocess.run(['bash', '-c', sh, 'bash', str(tmp_path / 'tail.sh'), str(tmp_path / 'now'), str(before), str(failed), str(tmp_path)],
                       capture_output=True, text=True, timeout=60, env={'PATH': os.environ['PATH']})
    assert r.returncode == 0, (r.returncode, r.stderr)
    assert r.stdout.splitlines()[-1] == 'rc=%d' % want_rc, r.stdout
    summary = (tmp_path / 'summary.txt').read_text(encoding='utf-8').splitlines()
    assert summary[-1].startswith('和期望一致的步骤：') and summary[-2].startswith('结束时：'), summary
    assert 'Xvfb :96=%d（起跑时 %d）' % (after, before) in summary[-2], summary[-2]
    note = [i for i, l in enumerate(summary) if l.startswith('注意：跑完多出了')]
    assert bool(note) == want_note, summary
    if want_note:
        assert note == [len(summary) - 3] and '1 个 Xvfb :96' in summary[note[0]], summary


def test_the_checklist_counts_the_xvfb_processes_on_its_display(tmp_path):
    """清单数的是这个显示号上的 Xvfb（按命令行开头认，只算本用户的）。只读审查把这个函数换成恒 0 时没有测试变红。"""
    src = bash_function((REPO / ACCEPT).read_text(encoding='utf-8'), 'xvfb_n')
    disp = unique_display()

    def count():
        fn = tmp_path / 'xvfb-n.sh'
        fn.write_text(src, encoding='utf-8')
        r = subprocess.run(['bash', '-c', '. "$1"; xvfb_n', 'bash', str(fn)], env={'PATH': os.environ['PATH'], 'DISP': disp}, capture_output=True, text=True, timeout=30)
        assert r.returncode == 0 and r.stderr == '', r.stderr
        return r.stdout.strip()
    try:
        assert count() == '0'
        start_xvfb(disp, REPO)
        assert count() == '1'
    finally:
        kill_xvfb(disp)
    assert count() == '0'


def step_function_source():
    lines = (REPO / ACCEPT).read_text(encoding='utf-8').splitlines()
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
