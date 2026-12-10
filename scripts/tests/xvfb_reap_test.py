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
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\n' + LAUNCHER_LINE + '\n'
                                  'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
                                  'echo "page: DS Bot file:///x/squashfs-root/resources/app/src/start/start.html"\n', encoding='utf-8')
    (m3 / 'crash-probe.mjs').write_text('const cmd = process.argv[3];\n'
                                        'const busy = process.env.SETTLE_FAKE_BUSY ? "true" : "false";\n'
                                        'process.stdout.write(cmd === "ready" ? JSON.stringify({chief: {id: "c"}, worker: "session-1"}) : cmd === "paused-count" ? "0" : busy);\n',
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


def settle_env(root, home, disp, tmp_path, busy=False):
    return {'PATH': os.environ['PATH'], 'HIVEBOT_REPO': str(REPO), 'FAKE_APP': str(tmp_path / 'x' / 'squashfs-root' / 'dsbot'),
            'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(tmp_path / 'standin.pid'),
            'SETTLE_CLOSE_WAIT': '2', 'TMPDIR': str(tmp_path), 'SETTLE_FAKE_BUSY': '1' if busy else ''}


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
            assert xvfb_pids(disp) == [], '被打断之后它起的 Xvfb 还在'
            assert list(tmp_path.glob('settle-xvfb.*')) == []
        finally:
            kill_app(env['FAKE_APP'])
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate()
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
    traps = [l for l in code_lines(text) if re.search(r'\btrap\b.*\bEXIT\b', l)]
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
        assert any('declare -F xvfb_reap_pidfile >/dev/null' in l for l in code), (rel, 'source 之后要确认函数在（文件可能是空的，或者不是这一份）')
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


# 把收尾写成一个函数、EXIT trap 调它的三份判据：抽出来的函数、要配的桩、收尾函数的名字、变量
IDLE_FUNCS = (['cleanup', 'row', 'app_count'], ['engines() { echo 0; }'], 'cleanup')
FOOT_FUNCS = (['cleanup', 'app_count'], [], 'cleanup')
FI_FUNCS = ['PROBE', 'app_count', 'close_app', 'proxy_stop', 'launch', 'on_exit']
IDLE_ENV = lambda s: dict(HERE=str(s.here), CDP='9447', DISP=s.disp, REPO=str(REPO), SHOTS=str(s.shots), H=str(s.home), TRIAL=str(s.work), APP_V='0.4.7', DONE=0, FAILS=0, PF=str(s.shots / 'xvfb.pid'))
FOOT_ENV = lambda s: dict(HERE=str(s.here), PORT='9444', DISP=s.disp, REPO=str(REPO), XVF=str(s.shots / 'xvfb.pid'), XYERR=str(s.work / 'xyerr'), TRIAL=str(s.work), H=str(s.home), SHOTS=str(s.shots), DONE=0, PF=str(s.shots / 'xvfb.pid'))
CLEANUPS = [(IDLE, *IDLE_FUNCS, IDLE_ENV), (FOOT, *FOOT_FUNCS, FOOT_ENV)]
FI_ENV = lambda s: dict(HERE=str(s.here), CDP='9445', T=str(s.t), CTL=str(s.t / 'fi-proxy.ctl'), DISP=s.disp, REPO=str(REPO), XVF=str(s.t / 'fi-xvfb.pid'), H=str(s.home), PF=str(s.t / 'fi-xvfb.pid'))

# 假的 node：记下每次调用；被当成 close-browser.mjs（或者最后一个参数是 close 的探针）调用时，替身应用就退出——像真的 Browser.close 那样
FAKE_NODE = '#!/usr/bin/env bash\n' \
            'echo "$*" >> "$FAKE_NODE_LOG"\n' \
            'case "$1" in *close-browser.mjs) kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null ;; esac\n' \
            'for a in "$@"; do last="$a"; done; if [ "$last" = close ]; then kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null; fi\n' \
            'exit 0\n'
# 调启动器之后先等替身把进程号写下来（真的启动器要等到团队窗口页才返回，这个是立刻返回）
WAIT_APP = 'for _ in $(seq 1 100); do [ -s "$FAKE_PIDFILE" ] && break; sleep 0.1; done'
# 假的启动器：像真的那样起一个替身应用（环境里带着这个 home 的 DS_BOT_HOME）。FAKE_LAUNCHER_FAIL=1 时什么都不起、退出 4（像「没等到团队窗口页」）
FAKE_LAUNCHER = ('#!/usr/bin/env bash\n'
                 '[ -z "${FAKE_LAUNCHER_FAIL:-}" ] || { echo "gui-up.sh：没等到团队窗口页（退出码 4）" >&2; exit 4; }\n'
                 'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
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

    def start_app(self):
        self.app_proc = subprocess.Popen(['bash', '-c', 'exec -a "$FAKE_APP" bash -c "$STAND_IN"'], stdout=DEVNULL, stderr=DEVNULL, start_new_session=True,
                                         env={'PATH': os.environ['PATH'], 'FAKE_APP': self.app,
                                              'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(self.standin_pidfile)})
        assert wait_for(lambda: self.standin_pidfile.exists() and fake_app_pids(self.app)), '替身应用没起来'

    def start_proxy(self):
        ctl = self.t / 'fi-proxy.ctl'
        self.proxy_proc = subprocess.Popen(['bash', '-c', 'while [ "$(cat "$CTL" 2>/dev/null)" != quit ]; do sleep 0.2; done'],
                                           stdout=DEVNULL, stderr=DEVNULL, start_new_session=True, env={'PATH': os.environ['PATH'], 'CTL': str(ctl)})
        (self.t / 'fi-proxy.pid').write_text('%d\n' % self.proxy_proc.pid, encoding='utf-8')

    def app_gone(self):
        return wait_for(lambda: fake_app_pids(self.app) == [])

    def proxy_gone(self):
        return wait_for(lambda: self.proxy_proc.poll() is not None)

    def run(self, funcs, stubs, body, env, launcher=False, fail=False):
        """把脚本里的函数原样抽出来，配上变量、替身和一段要执行的代码（body：脚本里的 trap 行、调启动器那一行……），跑一次。
        launcher=True 时在 HERE 下放一份假的启动器（替身应用由它起）。返回 (结果, 假 node 被调用的记录)。"""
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
             'FAKE_APP': self.app, 'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(self.standin_pidfile), 'FAKE_LAUNCHER_FAIL': '1' if fail else ''}
        e.update({k: str(v) for k, v in env.items()})
        pathlib.Path(env['PF']).write_text('%d\n' % self.xvfb, encoding='utf-8')      # 启动器起了 Xvfb 之后留下的记录
        r = subprocess.run(['bash', str(sh)], env=e, capture_output=True, text=True, timeout=180)
        return r, log.read_text(encoding='utf-8').splitlines()

    def close(self):
        if self.proxy_proc is not None and self.proxy_proc.poll() is None:
            self.proxy_proc.kill()
            self.proxy_proc.wait()
        kill_app(self.app)
        kill_xvfb(self.disp)


def closes(calls):
    return [c for c in calls if 'close-browser.mjs' in c or c.endswith(' close')]


@pytest.mark.parametrize('rel, funcs, stubs, name, make_env', CLEANUPS, ids=['idle-look', 'ui-footprint'])
def test_the_exit_cleanup_closes_the_app_and_reaps_the_xvfb_when_the_script_is_cut_short(tmp_path, rel, funcs, stubs, name, make_env):
    """判据中途被打断（没跑到结尾，EXIT trap 调到收尾）：先关掉它起的应用，再清它起的 Xvfb。
    只读审查指出这两份以前只清 Xvfb、不关应用（应用是 setsid 起的，收不到终端的信号）。这里直接调收尾函数；
    「起来了之后才挂上这个收尾」那一行由下面两条测试守着。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        env = make_env(s)
        s.start_app()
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
    """正常收尾之后（应用已经关了；界面核对那份还记了 DONE）：EXIT trap 只清 Xvfb，不再去关一次。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        env = make_env(s)
        env['DONE'] = 1          # 判据跑完（界面核对：结尾那次 close-browser 已经做过；空闲观感：打 PASS）
        r, calls = s.run([(rel, f) for f in funcs], stubs, name + '\necho "rc=$?"\n', env)
        assert xvfb_pids(s.disp) == [], '收尾没清 Xvfb'
        # 空闲观感那份照旧向（已经关掉的）调试口说一次 close-browser：端口已经没人听，什么也不会发生；界面核对那份不多这一次
        assert len(closes(calls)) == (1 if rel == IDLE else 0), ('应用已经关了，又去关了一次', calls)
        assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stdout, r.stderr)
        if rel == IDLE:
            assert 'RESULT: PASS' in r.stdout, r.stdout
    finally:
        s.close()


def foot_body(s, tail, fail=False):
    """界面核对那份从挂 trap 到调启动器的这一段，原样：两行 trap、调启动器那一行、它后面那行（把收尾换成 cleanup），再接 tail。"""
    launch, after = launcher_line_and_next(FOOT, 'XVFB_PIDFILE="$XVF" bash "$HERE/gui-up.sh"')
    assert after.startswith('trap cleanup EXIT'), ('调启动器之后的第一行代码应该是把收尾换成 cleanup：', after)
    # 起界面之前的那两行 trap 原样；启动器没起来界面时，脚本在调启动器那一行里就退出了（|| { …; exit 1; }），走不到把收尾换成 cleanup 的那一行
    before = [l for l in trap_lines(FOOT) if l != after]
    assert len(before) == 2, before
    later = [] if fail else [after]
    r, calls = s.run([(FOOT, f) for f in FOOT_FUNCS[0]], FOOT_FUNCS[1], '\n'.join(before + [launch] + later + [tail]) + '\n', FOOT_ENV(s), launcher=True, fail=fail)
    return r, calls, FOOT_ENV(s)


def test_the_ui_footprint_check_closes_its_app_when_it_is_cut_short_after_the_gui_came_up(tmp_path):
    """界面三处核对：界面起来了之后被打断（给脚本自己发 SIGTERM）——先关应用，再清 Xvfb，退出 143；起界面之前的那两行 trap 原样带着走。
    第一版用 UP=1 记「起来了」，标志是在测试没走到的地方置的，删掉它没有测试变红（变异 N13、N17 存活）。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        r, calls, env = foot_body(s, WAIT_APP + '; kill -TERM $$')
        assert r.returncode == 143, (r.returncode, r.stdout, r.stderr)
        assert s.standin_pidfile.exists(), '替身应用没起来过'
        assert s.app_gone() and xvfb_pids(s.disp) == [], ('被打断之后应用或 Xvfb 还在', r.stdout, r.stderr, calls)
        assert len(closes(calls)) == 1, calls
    finally:
        s.close()


def test_the_ui_footprint_check_closes_its_app_once_when_it_runs_to_the_end(tmp_path):
    """界面三处核对走完：结尾那次 close-browser 之后记 DONE，EXIT trap 不再关一次。"""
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
    """启动器没起来界面（退出码 4）：脚本退出 1，这时还没有应用要关，只清 Xvfb。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        r, calls, env = foot_body(s, '', fail=True)
        assert r.returncode == 1 and 'R0 FAIL' in r.stdout, (r.returncode, r.stdout, r.stderr)
        assert fake_app_pids(s.app) == [] and xvfb_pids(s.disp) == [], ('没起界面也留下了东西', calls)
        assert closes(calls) == [], calls
    finally:
        s.close()


def fi_body(s, tail):
    """故障注入那份：所有 trap 行原样，再接 tail（launch 是脚本自己的函数，替身应用由假启动器起）。"""
    return s.run([(FI, f) for f in FI_FUNCS], [], '\n'.join(trap_lines(FI) + [tail]) + '\n', FI_ENV(s), launcher=True)


def test_the_fault_injection_check_closes_its_app_and_stops_its_proxy_when_it_is_cut_short(tmp_path):
    """故障注入：界面起来了、转发在跑，这时被打断——先关应用、停转发，再清 Xvfb，退出 143。
    第一版用 APP_UP=1 记「起来了」，删掉它没有测试变红（变异 N17 存活）；现在「起来了之后才挂上关应用的收尾」这一行由 launch 自己做，这里真的调 launch。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_proxy()
        r, calls = fi_body(s, 'launch "$T/no-such.env" gui-g0; ' + WAIT_APP + '; kill -TERM $$')
        assert s.standin_pidfile.exists(), '替身应用没起来过'
        assert r.returncode == 143, (r.returncode, r.stdout, r.stderr)
        assert s.app_gone(), ('被打断之后应用还活着', r.stdout, r.stderr, calls)
        assert s.proxy_gone() and not (s.t / 'fi-proxy.pid').exists(), ('被打断之后转发还在', r.stdout, r.stderr)
        assert xvfb_pids(s.disp) == [], '被打断之后 Xvfb 还在'
        assert len(closes(calls)) == 1, calls
    finally:
        s.close()


def test_the_fault_injection_check_leaves_someone_elses_app_and_proxy_alone(tmp_path):
    """故障注入那份的开头：「已经有一个 DS-Bot 在跑」时退出 1，那时候它自己什么都没起——收尾不能去关别人的应用、停别人的转发。自己记下的 Xvfb 照清。"""
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
        s.start_app()
        s.start_proxy()
        r, calls = fi_body(s, 'echo "RESULT: FAIL (1)"; exit 1')
        assert r.returncode == 1 and 'RESULT: FAIL (1)' in r.stdout, (r.returncode, r.stdout, r.stderr)
        assert fake_app_pids(s.app) and s.proxy_proc.poll() is None and (s.t / 'fi-proxy.pid').exists(), '别人的应用或转发被动了'
        assert closes(calls) == [] and xvfb_pids(s.disp) == [], ('不该关应用；Xvfb 要清', calls)
    finally:
        s.close()


def test_the_fault_injection_check_does_not_close_anything_twice_after_a_normal_end(tmp_path):
    need_reap_allowed()
    s = Stage(tmp_path)
    try:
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
