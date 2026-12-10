"""scripts/lib/wait-window.sh（K-053）：等 DS-Bot 的团队窗口页只认「type 是 page、地址是 http://127.0.0.1[:端口]/」。

为什么要测这么多：第 29 轮独立审查指出第一版测试的盲区——静态检查只按拼写找（`wait_window` 只出现在一句 echo 里也算过）、
假的取清单命令不看地址、真实 curl 那一支没有用例、没有「先只有启动窗口、过一会儿团队窗口页才出现」的转换用例、
库找不到时启动器照样往下起界面却没有任何测试拦。"""
import http.server
import os
import pathlib
import re
import shutil
import signal
import socket
import subprocess
import threading
import time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
LIB = REPO / 'scripts' / 'lib' / 'wait-window.sh'
EVID = REPO / 'work' / 'p10-product-polish' / 'evidence'
GUI_UP = [
    'work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/gui-up.sh',
    'work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/gui-up.sh',
    'work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-up.sh',
]
AC1_LIB = 'work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh'
AC1_WALK = 'work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh'
DEMO = 'scripts/demo/demo-run.sh'
# 启动窗口的真实形状（m15/runs/startup-timing.txt）：也是 type=page，地址是 file:///…；它的 webSocketDebuggerUrl 里也有 127.0.0.1——
# 旧的两种 grep 都会把它当成「到了」。
STARTUP_URL = 'file:///tmp/bot-demo-047/squashfs-root/resources/app/src/start/start.html'
STARTUP = ('[{"type":"page","title":"DS Bot","url":"' + STARTUP_URL + '",'
           '"webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/1"}]')
TEAM = ('[{"type":"page","title":"DS Bot","url":"' + STARTUP_URL + '","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/1"},'
        '{"type":"page","title":"Chief — DS Bot","url":"http://127.0.0.1:34567/","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/2"}]')
ONLY_WEBVIEW = '[{"type":"webview","url":"http://127.0.0.1:1/","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/webview/1"}]'

# 假的取清单命令：把收到的地址记下来（一行一个），再回答。FAKE_HOLD = 前几次算「还没到时候」：FAKE_SILENT 时这几次不应当
# （调试口还没开），否则答 FAKE_STATE；过了这几次改答 FAKE_LATE（团队窗口页后来才出现）。FAKE_SLEEP = 每次应答拖多久。
FAKE = """#!/usr/bin/env bash
printf '%s\\n' "$1" >> "$FAKE_URLS"
n="$(cat "$FAKE_COUNT" 2>/dev/null || echo 0)"; echo $((n + 1)) > "$FAKE_COUNT"
if [ "$n" -ge "${FAKE_HOLD:-0}" ] && [ -n "$FAKE_LATE" ] && [ -f "$FAKE_LATE" ]; then
  [ -z "${FAKE_SLEEP:-}" ] || sleep "$FAKE_SLEEP"; cat "$FAKE_LATE"; exit 0
fi
if [ "$n" -lt "${FAKE_HOLD:-0}" ] && [ -n "${FAKE_SILENT:-}" ]; then exit 7; fi
[ -f "$FAKE_STATE" ] || exit 7
[ -z "${FAKE_SLEEP:-}" ] || sleep "$FAKE_SLEEP"
cat "$FAKE_STATE"
"""


def call(tmp_path, body, fn, *args, hold=0, late=None, silent=False, slow=0, curl=None, real=False, timeout=60):
    """调一次库里的函数。body = 调试口的假应答（None = 没应答）。默认用假的取清单命令；real=True 时走库自己的 curl。
    返回 (退出码, 用时秒, stderr, 取清单时用的地址列表)。"""
    state, latef, urls, count = tmp_path / 'list.json', tmp_path / 'late.json', tmp_path / 'urls', tmp_path / 'count'
    for f in (state, latef, urls, count):
        f.unlink(missing_ok=True)
    if body is not None:
        state.write_text(body, encoding='utf-8')
    if late is not None:
        latef.write_text(late, encoding='utf-8')
    fake = tmp_path / 'fake-curl'
    fake.write_text(FAKE, encoding='utf-8')
    fake.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith('WAIT_WINDOW_') and not k.startswith('FAKE_') and 'proxy' not in k.lower()}
    if not real:
        env['WAIT_WINDOW_CURL'] = str(fake) if curl is None else curl
    env.update(FAKE_URLS=str(urls), FAKE_STATE=str(state), FAKE_COUNT=str(count), FAKE_LATE=str(latef) if late is not None else '',
               FAKE_HOLD=str(hold), FAKE_SLEEP=str(slow), FAKE_SILENT='1' if silent else '')
    t0 = time.monotonic()
    r = subprocess.run(['bash', '-c', '. "$1"; shift; "$@"', 'x', str(LIB), fn, *args], env=env, capture_output=True, text=True, timeout=timeout)
    got = urls.read_text(encoding='utf-8').splitlines() if urls.exists() else []
    return r.returncode, round(time.monotonic() - t0, 2), r.stderr, got


def test_the_startup_window_alone_is_not_the_team_window(tmp_path):
    rc, _, err, _ = call(tmp_path, STARTUP, 'window_page_ready', '9333')
    assert rc == 1, (rc, err)


def test_the_team_window_is_recognised_even_next_to_the_startup_window(tmp_path):
    rc, _, err, urls = call(tmp_path, TEAM, 'window_page_ready', '9333')
    assert rc == 0, (rc, err)
    assert urls == ['http://127.0.0.1:9333/json/list'], urls      # 取的就是这个端口的页面清单


def test_a_page_that_is_not_the_team_window_is_not_enough(tmp_path):
    rc, _, err, _ = call(tmp_path, ONLY_WEBVIEW, 'window_page_ready', '9333')
    assert rc == 1, (rc, err)


@pytest.mark.parametrize('url', ['http://127.0.0.1.evil.example/', 'http://127.0.0.10:80/x', 'http://localhost:34567/'])
def test_lookalike_hosts_are_not_the_team_window(tmp_path, url):
    # 「以 http://127.0.0.1 开头」会放行 127.0.0.1.evil.example 和 127.0.0.10：主机必须就是 127.0.0.1
    rc, _, err, _ = call(tmp_path, '[{"type":"page","title":"Chief — DS Bot","url":"' + url + '"}]', 'window_page_ready', '9333')
    assert rc == 1, (rc, err)


def test_a_silent_debug_port_is_reported_as_such(tmp_path):
    rc, _, err, _ = call(tmp_path, None, 'window_page_ready', '9333')
    assert rc == 2 and 'Traceback' not in err, (rc, err)


@pytest.mark.parametrize('body', ['{"error":"No such target"}', '["x"]', '<html>404</html>', ''])
def test_an_answer_that_is_not_a_page_list_is_reported_as_such(tmp_path, body):
    # 是 JSON 但不是清单、不是 JSON、空应答：都是「调试口没好好应答」（2），不是「应答了但没有」（1）
    rc, _, err, _ = call(tmp_path, body, 'window_page_ready', '9333')
    assert rc == 2 and 'Traceback' not in err, (rc, err)


def test_an_empty_page_list_means_answered_but_no_window(tmp_path):
    rc, _, err, _ = call(tmp_path, '[]', 'window_page_ready', '9333')
    assert rc == 1, (rc, err)


def test_wait_gives_up_after_the_limit_when_only_the_startup_window_shows(tmp_path):
    rc, secs, err, _ = call(tmp_path, STARTUP, 'wait_window', '9333', '1.2', '0.3')
    assert rc == 1 and 1.2 <= secs < 8, (rc, secs, err)


def test_the_limit_is_wall_clock_even_when_answers_are_slow(tmp_path):
    # 以前的时限只数 sleep，每次取清单的时间不算：应答慢时「最多 1 秒」能等到 3 秒以上
    rc, secs, err, _ = call(tmp_path, STARTUP, 'wait_window', '9333', '1', '0.2', slow=0.4)
    assert rc == 1 and 1.0 <= secs < 2.4, (rc, secs, err)


def test_wait_returns_as_soon_as_the_team_window_is_there(tmp_path):
    rc, secs, err, _ = call(tmp_path, TEAM, 'wait_window', '9333', '10', '0.3')
    assert rc == 0 and secs < 3, (rc, secs, err)


def test_the_team_window_showing_up_after_the_startup_window_is_caught(tmp_path):
    # 真实时序：前两秒多只有启动窗口，之后团队窗口页才出现
    rc, secs, err, urls = call(tmp_path, STARTUP, 'wait_window', '9333', '10', '0.2', hold=2, late=TEAM)
    assert rc == 0 and 3 <= len(urls) <= 4, (rc, secs, err, urls)


def test_a_debug_port_that_opens_late_is_waited_for(tmp_path):
    rc, secs, err, urls = call(tmp_path, None, 'wait_window', '9333', '10', '0.2', hold=2, late=TEAM, silent=True)
    assert rc == 0 and 3 <= len(urls) <= 4, (rc, secs, err, urls)


@pytest.mark.parametrize('args', [('9333', 'abc', '0.2'), ('9333', '1', '0'), ('9333', '-1', '0.2'), ('9333', '1', 'x'), ('abc', '1', '0.2')])
def test_bad_limit_step_or_port_is_refused_at_once(tmp_path, args):
    # 以前 wait_window <端口> 1 0 和 wait_window <端口> abc 0.2 都永不超时
    rc, secs, err, _ = call(tmp_path, STARTUP, 'wait_window', *args)
    assert rc == 2 and secs < 3 and 'wait-window' in err, (rc, secs, err)


def test_the_test_hook_must_be_an_executable_path(tmp_path):
    # WAIT_WINDOW_CURL 以前可以是任何串：写成「curl -s」时整串被当成命令名，取不到清单也不报错，只是等满时限
    rc, secs, err, _ = call(tmp_path, TEAM, 'wait_window', '9333', '30', curl='curl -s')
    assert rc == 2 and secs < 3 and 'WAIT_WINDOW_CURL' in err, (rc, secs, err)
    rc, _, err, _ = call(tmp_path, TEAM, 'window_page_ready', '9333', curl=str(tmp_path / 'no-such-curl'))
    assert rc == 2 and 'WAIT_WINDOW_CURL' in err, (rc, err)


def test_wait_any_page_accepts_the_startup_window(tmp_path):
    rc, _, err, _ = call(tmp_path, STARTUP, 'wait_any_page', '9333', '1', '0.2')
    assert rc == 0, (rc, err)


def test_wait_any_page_still_gives_up_when_nothing_answers(tmp_path):
    rc, secs, err, _ = call(tmp_path, None, 'wait_any_page', '9333', '1', '0.2')
    assert rc == 1 and 1.0 <= secs < 8, (rc, secs, err)


class _Port(http.server.BaseHTTPRequestHandler):
    answers = []      # 依次弹出一个应答；只剩最后一个时一直用它

    def do_GET(self):
        if self.path != '/json/list':
            self.send_response(404)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(b'<html>404</html>')
            return
        body = _Port.answers.pop(0) if len(_Port.answers) > 1 else _Port.answers[0]
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body.encode('utf-8'))

    def log_message(self, *args):
        pass


@pytest.fixture
def debug_port():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), _Port)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _Port.answers = []
    yield str(srv.server_address[1])
    srv.shutdown()
    srv.server_close()


def real(fn, *args):
    """不设 WAIT_WINDOW_CURL：走库自己的 curl（第一版把命令写成字符串的毛病就在这一支，以前没有用例）。"""
    env = {k: v for k, v in os.environ.items() if not k.startswith('WAIT_WINDOW_') and 'proxy' not in k.lower()}
    t0 = time.monotonic()
    r = subprocess.run(['bash', '-c', '. "$1"; shift; "$@"', 'x', str(LIB), fn, *args], env=env, capture_output=True, text=True, timeout=60)
    return r.returncode, round(time.monotonic() - t0, 2), r.stderr


def test_real_curl_sees_the_team_window_once_it_shows_up(debug_port):
    _Port.answers = [STARTUP, TEAM]
    rc, secs, err = real('wait_window', debug_port, '5', '0.2')
    assert rc == 0 and secs < 4, (rc, secs, err)


def test_real_curl_gives_up_on_the_startup_window_only(debug_port):
    _Port.answers = [STARTUP]
    rc, secs, err = real('wait_window', debug_port, '1', '0.2')
    assert rc == 1 and 1.0 <= secs < 3, (rc, secs, err)


def test_real_curl_says_so_when_the_port_answers_something_else(debug_port):
    _Port.answers = ['<html>404</html>']
    rc, _, err = real('window_page_ready', debug_port)
    assert rc == 2 and 'Traceback' not in err, (rc, err)


def test_real_curl_says_so_when_nothing_listens():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = str(s.getsockname()[1])
    s.close()
    rc, _, err = real('window_page_ready', port)
    assert rc == 2, (rc, err)


def test_the_idle_look_launcher_is_still_a_symlink_to_the_long_one():
    short = EVID / 'm2-idle-look-2026-12-08/scripts/gui-up.sh'
    assert short.is_symlink() and short.resolve() == (EVID / 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh').resolve()


@pytest.mark.parametrize('rel', GUI_UP + [AC1_LIB])
def test_launchers_stop_right_away_when_the_library_cannot_be_loaded(rel):
    text = (REPO / rel).read_text(encoding='utf-8')
    assert re.search(r'^\s*(?:\.|source) "\$REPO/scripts/lib/wait-window\.sh" \|\| \{', text, re.M), rel


CALL = re.compile(r'\bwait_(?:window|pages|any_page)\b')      # 调用（wait_pages; 也算）
QUOTED = re.compile(r"'[^']*'")


def own_code(rel):
    """这份脚本自己的代码行：去掉注释行，去掉单引号里的内容（那是「模拟机里另跑的命令」）。"""
    out = []
    for line in (REPO / rel).read_text(encoding='utf-8').splitlines():
        if not line.lstrip().startswith('#'):
            out.append(QUOTED.sub("''", line))
    return out


def test_every_window_launcher_waits_for_the_team_window_page_and_uses_the_result():
    bad = []
    for rel in GUI_UP + [AC1_LIB, AC1_WALK, DEMO]:
        code = own_code(rel)
        calls = [l for l in code if CALL.search(l) and not re.match(r'\s*wait_(?:window|pages|any_page)\s*\(\)', l)
                 and not re.match(r'\s*(?:echo|note|mark|ok|bad|row|printf)\b', l)]
        if rel == AC1_LIB:
            # 它只负责转发：wait_pages() { wait_window "$CDP_PORT" 60; }
            if not any(re.match(r'\s*wait_pages\(\) \{ wait_window "\$CDP_PORT" 60; \}', l) for l in code):
                bad.append((rel, 'wait_pages 没有交给 wait_window'))
        elif not calls:
            bad.append((rel, '没有调用 wait_window / wait_pages（只在说明文字里出现不算）'))
        if any(re.search(r'\|\|\s*true\b', l) for l in calls):
            bad.append((rel, '等不到窗口也照常往下走（|| true）'))
        # 旧的两种宽条件不许再自己写；要等启动窗口就用有名字的 wait_any_page，并写明原因
        if any(re.search(r'\bgrep\b.*(?:"page"|127\.0\.0\.1)', l) for l in code):
            bad.append((rel, '还在用宽条件等窗口'))
        if rel not in (AC1_WALK, DEMO) and any(re.search(r'\bsleep [36]\b', l) for l in code):
            bad.append((rel, '靠固定 sleep 顶替等窗口'))
    # demo-run.sh：每次 launch 之后紧接着要有人等窗口（它的启动命令在「模拟机」的引号里，上面那条 grep 规则看不到）。
    # wait_* 成功之后再 sleep 几秒让界面画完是允许的——那是等窗口之后的缓一缓，不是拿 sleep 顶替等窗口。
    code = own_code(DEMO)
    for i, l in enumerate(code):
        if re.match(r'\s*launch\s*$', l) and not any(CALL.search(x) for x in code[i + 1:i + 3]):
            bad.append((DEMO, 'launch 之后没有等窗口：' + l.strip()))
    assert bad == [], bad


@pytest.mark.parametrize('rel', GUI_UP)
def test_a_launcher_refuses_before_starting_anything_when_the_checkout_has_no_wait_window(tmp_path, rel):
    # 第 29 轮独立审查：库找不到时三份 gui-up.sh 照样起应用，再报「60 秒内没等到团队窗口页」。现在必须当场退出 2。
    nolib = tmp_path / 'nolib'
    nolib.mkdir()
    env = {'PATH': os.environ['PATH'], 'HOME': str(tmp_path / 'home'), 'HIVEBOT_REPO': str(nolib)}
    t0 = time.monotonic()
    # 显示号带进程号，几乎不会和别人的撞；即便撞上，也只清这次测试期间新起来的 Xvfb（第一版是把机器上所有 Xvfb :99 都杀掉）。
    disp = ':%d' % (200 + os.getpid() % 700)
    before = xvfb_pids(disp)
    r = subprocess.run(['bash', str(REPO / rel), str(tmp_path / 'trial'), str(tmp_path / 'h'), disp, free_port(), str(tmp_path / 'gui.log')],
                       env=env, capture_output=True, text=True, timeout=60)
    left = [p for p in xvfb_pids(disp) if p not in before]
    for p in left:
        os.kill(p, signal.SIGTERM)
    assert r.returncode == 2 and 'wait-window' in r.stderr, (r.returncode, r.stderr, r.stdout)
    assert time.monotonic() - t0 < 20
    assert not (tmp_path / 'h').exists() and not left      # 连 home 目录都没建，没有 Xvfb，更没有应用


def test_the_clean_install_walk_refuses_when_the_checkout_has_no_wait_window(tmp_path):
    nolib = tmp_path / 'nolib'
    nolib.mkdir()
    app = tmp_path / 'DS-Bot-0.4.7-linux-x86_64.AppImage'
    app.write_bytes(b'not really an AppImage')
    env = {'PATH': os.environ['PATH'], 'HOME': str(tmp_path / 'home'), 'HIVEBOT_REPO': str(nolib), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key'}
    r = subprocess.run(['bash', str(REPO / AC1_WALK), str(tmp_path / 'run'), str(app)], env=env, capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and 'wait-window' in r.stderr, (r.returncode, r.stderr, r.stdout)
    assert not (tmp_path / 'run' / 'home').exists()      # 模拟机的 home 都没建，什么都没起


# ---- 第二轮返修（整改复查 PR #59）：启动器和采样脚本的行为，不只看拼写 ----
LONG_DIR = pathlib.Path('work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts')
TIMING = 'work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/startup-timing.sh'


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = str(s.getsockname()[1])
    s.close()
    return port


def xvfb_pids(disp):
    r = subprocess.run(['pgrep', '-u', str(os.getuid()), '-f', '^Xvfb ' + re.escape(disp) + '( |$)'], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def launcher_copy(tmp_path, lib_text=None):
    """把长版启动器连它要用的库、close-browser.mjs 复制成一个独立的小检出（行为测试用；原检出不动）。"""
    repo = tmp_path / 'repo'
    (repo / 'scripts/lib').mkdir(parents=True)
    (repo / 'scripts/lib/wait-window.sh').write_text(LIB.read_text(encoding='utf-8') if lib_text is None else lib_text, encoding='utf-8')
    here = repo / LONG_DIR
    here.mkdir(parents=True)
    for name in ('gui-up.sh', 'close-browser.mjs'):
        (here / name).write_bytes((REPO / LONG_DIR / name).read_bytes())
    return repo, here / 'gui-up.sh'


def fake_app_name(tmp_path):
    return str(tmp_path / 'x' / 'squashfs-root' / 'dsbot')


def fake_app_pids(name):
    r = subprocess.run(['pgrep', '-u', str(os.getuid()), '-f', '^' + re.escape(name) + '( |$)'], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def stand_in(ignore_term):
    """替身进程的循环体（一段 bash -c）：命令行的开头看起来像 DS-Bot 的主进程（由下面 exec -a 指定），环境里带着这个 home 的
    DS_BOT_HOME——启动器就靠这两样认「自己起的应用」。ignore_term 时不理 SIGTERM，用来看 SIGKILL 那一段。
    注意不能做成带 #! 的脚本文件：内核执行脚本文件时用的是文件路径，exec -a 给的名字会被丢掉，命令行开头就不是那个样子了
    （第一版就是这样，替身从来没被启动器认出来，测试却全绿；靠变异检查发现的）。"""
    return ('trap "" TERM; ' if ignore_term else '') + 'while :; do sleep 1; done'


def stub_the_launch(up):
    """把副本里「起 Xvfb」「起应用」两行换掉：前者空操作，后者起上面那个替身。两行都必须真的换到，
    否则测试会去起真的 Xvfb 和真的应用。"""
    lines = up.read_text(encoding='utf-8').splitlines(keepends=True)
    a = [i for i, l in enumerate(lines) if l.startswith('  setsid nohup Xvfb "$DISP"')]
    b = [i for i, l in enumerate(lines) if l.startswith('env -u ELECTRON_RUN_AS_NODE')]
    assert len(a) == 1 and len(b) == 1, (a, b)
    lines[a[0]] = '  :\n'
    lines[b[0]] = 'DS_BOT_HOME="$H/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'

    up.write_text(''.join(lines), encoding='utf-8')


def run_launcher(up, tmp_path, env, port, disp=':98', cwd=None):
    (tmp_path / 'trial').mkdir(exist_ok=True)
    env = dict({'PATH': os.environ['PATH'], 'HOME': str(tmp_path / 'home')}, **env)
    return subprocess.run(['bash', str(up), str(tmp_path / 'trial'), str(tmp_path / 'h'), disp, port, str(tmp_path / 'gui.log')],
                          env=env, cwd=cwd, capture_output=True, text=True, timeout=90)


def test_the_three_launcher_copies_are_byte_identical():
    # 三份实体启动器必须逐字节相同：改了一份就要同步另外两份（第四份是软链，上面有测试）。
    bodies = [(REPO / rel).read_bytes() for rel in GUI_UP]
    assert bodies[0] == bodies[1] == bodies[2], [rel.split('/')[3] for rel in GUI_UP]


def test_a_launcher_refuses_when_the_library_file_has_no_wait_window(tmp_path):
    # 文件在、但是空的：source 得进去，可里面没有 wait_window。以前会先起应用，再报 command not found、退出 4。
    # 起界面那两行也换成空操作和替身（第二次验收复验指出）：这道检查一旦没了，启动器会真的去起 Xvfb，
    # 测试失败时就把它留在机器上。收尾时按进程号清掉这次新起来的 Xvfb 和替身，再报失败。
    repo, up = launcher_copy(tmp_path, lib_text='# 文件在，但是空的\n')
    si = stand_in(False)
    stub_the_launch(up)
    fake = fake_app_name(tmp_path)
    before = set(xvfb_pids(':98'))
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key',
                                    'FAKE_APP': fake, 'STAND_IN': si}, free_port())
    try:
        assert r.returncode == 2 and 'wait_window' in r.stderr, (r.returncode, r.stderr, r.stdout)
        assert not (tmp_path / 'h').exists()
        assert fake_app_pids(fake) == []
    finally:
        for p in fake_app_pids(fake):
            os.kill(p, signal.SIGKILL)
        for p in set(xvfb_pids(':98')) - before:
            os.kill(p, signal.SIGTERM)


def test_a_launcher_without_any_key_exits_3_and_says_where_it_looked(tmp_path):
    repo, up = launcher_copy(tmp_path)
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSBOT_KEYFILE': str(tmp_path / 'no-such.env')}, free_port())
    assert r.returncode == 3, (r.returncode, r.stderr, r.stdout)
    # 三处都查过了，报错里三处都要列出来（第一版不管走没走到都写「本检出的 app/ui/.env」，整改复查指出列多了）
    for needle in ('退出码 3', 'DSH_LITELLM_API_KEY', 'no-such.env', 'app/ui/.env'):
        assert needle in r.stderr, (needle, r.stderr)
    assert not (tmp_path / 'h').exists()


def test_a_bad_wait_window_curl_is_a_configuration_error_not_a_timeout(tmp_path):
    # WAIT_WINDOW_CURL 不是一个可执行文件的路径：库立刻返回 2。启动器要按「用不了」处理（退出 2），不能报成「60 秒内没等到」。
    repo, up = launcher_copy(tmp_path)
    si = stand_in(False)
    stub_the_launch(up)
    fake = fake_app_name(tmp_path)
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key', 'WAIT_WINDOW_CURL': 'curl -s',
                                    'FAKE_APP': fake, 'STAND_IN': si}, free_port())
    assert r.returncode == 2, (r.returncode, r.stderr, r.stdout)
    assert 'WAIT_WINDOW_CURL' in r.stderr and '退出码 2' in r.stderr, r.stderr
    assert fake_app_pids(fake) == []


@pytest.mark.parametrize('ignore_term', [False, True], ids=['sigterm', 'sigkill'])
def test_a_launcher_that_never_sees_the_team_window_closes_its_own_app_and_exits_4(tmp_path, ignore_term):
    """等不到团队窗口页：退出 4，并关掉自己起的应用。调试口没应答时没有东西可以「优雅」，不再干等 15 秒，直接 SIGTERM；
    替身不理 SIGTERM 时 5 秒后 SIGKILL。退出码 4 的实走记录里真实应用是健康的、走的是 Browser.close，这两段以前没有实走过。"""
    repo, up = launcher_copy(tmp_path)
    si = stand_in(ignore_term)
    stub_the_launch(up)
    fake = fake_app_name(tmp_path)
    t0 = time.monotonic()
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key', 'GUI_UP_WAIT_SECS': '2',
                                    'FAKE_APP': fake, 'STAND_IN': si}, free_port())
    try:
        assert r.returncode == 4, (r.returncode, r.stderr, r.stdout)
        assert '没等到团队窗口页' in r.stderr and 'Traceback' not in r.stderr, r.stderr
        assert fake_app_pids(fake) == [], '替身进程还在：启动器没关掉自己起的应用'
        assert time.monotonic() - t0 < 25
    finally:
        # 断言失败时替身可能还活着（验收复验做变异检查时就留下过一个不理 SIGTERM 的）：先清掉，再报失败
        for p in fake_app_pids(fake):
            os.kill(p, signal.SIGKILL)


def test_a_launcher_that_sees_the_team_window_prints_its_address_without_the_token(tmp_path, debug_port):
    # 团队窗口页的地址带着只在这台机器上、这一次运行里有效的 token：启动器打印地址时只留问号前面的部分。
    repo, up = launcher_copy(tmp_path)
    si = stand_in(False)
    stub_the_launch(up)
    fake = fake_app_name(tmp_path)
    _Port.answers = ['[{"type":"page","title":"Chief — DS Bot","url":"http://127.0.0.1:%s/?token=SECRETTOKEN123",'
                     '"webSocketDebuggerUrl":"ws://127.0.0.1:1/devtools/page/2"}]' % debug_port]
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key', 'FAKE_APP': fake, 'STAND_IN': si}, debug_port)
    try:
        assert r.returncode == 0, (r.returncode, r.stderr, r.stdout)
        assert 'http://127.0.0.1:%s/' % debug_port in r.stdout, r.stdout
        assert 'SECRETTOKEN123' not in r.stdout + r.stderr, (r.stdout, r.stderr)
    finally:
        for p in fake_app_pids(fake):      # 这条路上启动器按设计把应用留着；它是我们起的替身，自己清
            os.kill(p, signal.SIGKILL)


def test_the_launcher_starts_its_xvfb_from_inside_the_checkout_whatever_the_callers_directory(tmp_path, debug_port):
    """scripts/bot-reap 只清工作目录（或命令行）落在它白名单里的进程，调用方收尾时靠它清启动器起的 Xvfb（scripts/lib/xvfb.sh）。
    所以启动器在仓库根目录下起 Xvfb，不看调用方当时在哪个目录（第 32 轮只读审查 A4：以前继承调用方的工作目录，
    从白名单之外的目录调它，收尾时就清不掉）。这里不换掉起 Xvfb 那一行——要的就是真的 Xvfb；应用换成替身。
    XVFB_PIDFILE、GUI_UP_T0 给相对路径：启动器下面要 cd 到仓库根，相对路径得先按调用方当时所在的目录变成绝对的
    （整改复查 N7：第一版只转了 TRIAL、H、LOG，相对的 pidfile 落到了仓库根下面，调用方收尾时读不到，Xvfb 留下）。"""
    repo, up = launcher_copy(tmp_path)
    lines = up.read_text(encoding='utf-8').splitlines(keepends=True)
    b = [i for i, l in enumerate(lines) if l.startswith('env -u ELECTRON_RUN_AS_NODE')]
    assert len(b) == 1, b
    lines[b[0]] = 'DS_BOT_HOME="$H/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
    up.write_text(''.join(lines), encoding='utf-8')
    fake = fake_app_name(tmp_path)
    disp = ':%d' % (200 + os.getpid() % 700)      # 不用 :98：别的测试在那里起停 Xvfb
    _Port.answers = ['[{"type":"page","title":"Chief — DS Bot","url":"http://127.0.0.1:%s/","webSocketDebuggerUrl":"ws://127.0.0.1:1/devtools/page/2"}]' % debug_port]
    elsewhere = tmp_path / 'elsewhere'           # 调用方所在的目录：既不是仓库，也不在 bot-reap 的白名单里
    elsewhere.mkdir()
    pidfile = elsewhere / 'xvfb.pid'             # 调用方给的是相对路径（见函数说明）
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSH_LITELLM_API_KEY': 'dummy-not-a-real-key', 'FAKE_APP': fake, 'STAND_IN': stand_in(False),
                                    'XVFB_PIDFILE': 'xvfb.pid', 'GUI_UP_T0': 't0'}, debug_port, disp, cwd=str(elsewhere))
    try:
        assert r.returncode == 0, (r.returncode, r.stderr, r.stdout)
        pids = xvfb_pids(disp)
        assert len(pids) == 1 and pidfile.exists() and pidfile.read_text(encoding='utf-8').strip() == str(pids[0]), (pids, r.stderr, list(elsewhere.iterdir()))
        assert (elsewhere / 't0').exists() and not (repo / 'xvfb.pid').exists() and not (repo / 't0').exists(), '相对路径被算到仓库根下面去了'
        assert os.readlink('/proc/%d/cwd' % pids[0]) == os.path.realpath(repo), 'Xvfb 的工作目录不是仓库根：调用方从别的目录调启动器时，bot-reap 不肯清它'
    finally:
        for p in fake_app_pids(fake):      # 这条路上启动器按设计把应用留着；它是我们起的替身，自己清
            os.kill(p, signal.SIGKILL)
        for p in xvfb_pids(disp):
            os.kill(p, signal.SIGTERM)


def test_place_that_print_page_addresses_keep_only_what_precedes_the_question_mark():
    assert '.split("?")[0]' in (REPO / TIMING).read_text(encoding='utf-8')
    assert (REPO / GUI_UP[0]).read_text(encoding='utf-8').count('.split("?")[0]') >= 2      # 等到了、没等到各一处


def test_the_key_falls_back_to_the_checkouts_env_file_when_the_named_file_has_none(tmp_path, debug_port):
    # 调用方指定的文件里没有 key 时，回落到本检出的 app/ui/.env，而不是直接退出 3（和「环境变量 > 指定文件 > 本检出」的说法一致）。
    repo, up = launcher_copy(tmp_path)
    (repo / 'app/ui').mkdir(parents=True)
    (repo / 'app/ui/.env').write_text('LITELLM_MASTER_KEY=dummy-not-a-real-key\n', encoding='utf-8')
    si = stand_in(False)
    stub_the_launch(up)
    fake = fake_app_name(tmp_path)
    _Port.answers = ['[{"type":"page","title":"Chief — DS Bot","url":"http://127.0.0.1:%s/","webSocketDebuggerUrl":"ws://127.0.0.1:1/devtools/page/2"}]' % debug_port]
    r = run_launcher(up, tmp_path, {'HIVEBOT_REPO': str(repo), 'DSBOT_KEYFILE': str(tmp_path / 'no-such.env'), 'FAKE_APP': fake, 'STAND_IN': si}, debug_port)
    try:
        assert r.returncode == 0, (r.returncode, r.stderr, r.stdout)
        assert 'dummy-not-a-real-key' not in r.stdout + r.stderr        # key 只进应用进程的环境，不打印
    finally:
        for p in fake_app_pids(fake):
            os.kill(p, signal.SIGKILL)


def test_the_settle_script_and_the_acceptance_runner_parse_and_keep_their_order():
    """安顿脚本（settle-home.sh）和验收清单（accept.sh）是第 29 轮第二轮返修加的。清单的排法出过错：在同一个 home 上先做
    启动时序采样和退出码 4 实走（起了界面又很快退出），接着跑要求 worker 空闲的判据，两次都在前提检查上中止。"""
    d = REPO / 'work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts'
    for name in ('settle-home.sh', 'accept.sh'):
        assert subprocess.run(['bash', '-n', str(d / name)], capture_output=True, text=True).returncode == 0, name
    text = (d / 'accept.sh').read_text(encoding='utf-8')
    order = [text.index('step %s ' % n) for n in ('04-exit-code-4', '04b-settle', '05-crash-recovery', '06-idle-look')]
    assert order == sorted(order), '安顿（04b）必须排在崩溃恢复、空闲观感之前'
    assert 'File & shell' not in text          # 成员 Bot 的名字是 Chief 在每个 home 里自己起的，不能写死


def test_settle_script_does_not_truncate_the_callers_record(tmp_path):
    """settle-home.sh 第一版把启动器的输出重定向到 `${SETTLE_OUT:-/dev/stdout}`：调用方的输出是普通文件时（验收清单就是这样写的），
    `> /dev/stdout` 会把这个文件截掉，那一步的记录丢了头一行（start）。2026-12-10 从记录里抽读数、取不到起点才发现。
    这里用假的启动器和探针把脚本走一遍（假的 state 里没有 worker，所以它以退出码 1 结束），只看调用方的记录还在不在。"""
    src = REPO / 'work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/settle-home.sh'
    root = tmp_path / 'x'
    m15 = root / 'm15/scripts'
    m3 = root / 'm3-crash-recovery-2026-12-08/scripts'
    m15.mkdir(parents=True)
    m3.mkdir(parents=True)
    shutil.copyfile(src, m15 / 'settle-home.sh')
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\necho "page: DS Bot file:///x/squashfs-root/resources/app/src/start/start.html"\n', encoding='utf-8')
    (m3 / 'crash-probe.mjs').write_text('process.stdout.write(process.argv[3] === "ready" ? JSON.stringify({chief: {id: "c"}, worker: ""}) : "")\n', encoding='utf-8')
    (m3 / 'close-browser.mjs').write_text('', encoding='utf-8')
    home = tmp_path / 'home-fresh'
    home.mkdir()
    out = tmp_path / 'record.txt'
    with open(out, 'w') as f:
        subprocess.run(['bash', '-c', 'echo "start 00:00:01"; bash "$1" "$2" "$3"; echo "rc=$?"', 'bash', str(m15 / 'settle-home.sh'), str(root), str(home)],
                       stdout=f, stderr=subprocess.STDOUT, timeout=120, env=dict(os.environ, HIVEBOT_REPO=str(REPO)))   # 清 Xvfb 的函数从仓库里取（第 32 轮）
    text = out.read_text(encoding='utf-8')
    assert text.startswith('start 00:00:01\n'), '调用方记录的头一行被截掉了：' + text[:200]
    assert '没有 worker Bot' in text and text.rstrip().endswith('rc=1'), text


def test_the_busy_worker_messages_of_both_idle_checks_point_at_the_settle_script():
    """验收复验（N4）：崩溃恢复的「worker 现在不是空闲的」提示还是「用 fresh-boot.sh 刚建好的 home 再跑」，没提 settle-home.sh
    （空闲观感那份第二轮返修时改了）。两份都要指向安顿脚本。"""
    for rel in ('m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh', 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh'):
        lines = [l for l in (EVID / rel).read_text(encoding='utf-8').splitlines() if 'worker 现在不是空闲的' in l]
        assert len(lines) == 1, (rel, len(lines))
        assert 'settle-home.sh' in lines[0], (rel, lines[0][:200])


def test_the_startup_timing_script_cleans_up_when_the_app_never_starts(tmp_path):
    """验收复验（N5、N9）：采样脚本在「应用没有启动」那条路上直接 exit，不经过收尾，会留下 mktemp 建的临时目录。
    现在哪条路退出都走收尾，启动器的退出码原样带出。用假的启动器（读不到 key，退出 3）把这条早退走一遍。
    假的 close-browser.mjs 是空文件：这条测试不连任何调试口。"""
    root = tmp_path / 'x'
    m15, m3 = root / 'm15/scripts', root / 'm3-crash-recovery-2026-12-08/scripts'
    m15.mkdir(parents=True)
    m3.mkdir(parents=True)
    shutil.copyfile(REPO / TIMING, m15 / 'startup-timing.sh')
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\necho "启动器：三处都没有 key（退出码 3）" >&2\nexit 3\n', encoding='utf-8')
    (m3 / 'close-browser.mjs').write_text('', encoding='utf-8')
    tmp = tmp_path / 'tmp'
    tmp.mkdir()
    home = tmp_path / 'home-fresh'
    home.mkdir()
    r = subprocess.run(['bash', str(m15 / 'startup-timing.sh'), str(tmp_path), str(home)], env={'PATH': os.environ['PATH'], 'TMPDIR': str(tmp)},
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 3, (r.returncode, r.stdout, r.stderr)
    assert '应用没有启动' in r.stdout and '退出码 3' in r.stdout and '收尾：' in r.stdout, r.stdout
    assert list(tmp.iterdir()) == [], '临时目录没清：%s' % list(tmp.iterdir())


@pytest.mark.parametrize('closes', [True, False], ids=['app-exited', 'app-still-alive'])
def test_the_settle_script_fails_when_its_own_app_survives_the_close(tmp_path, closes):
    """验收复验（N6）：settle-home.sh 第一版收尾之后应用还在时只报个数，退出码仍是 0。后面的判据还要在同一个 home 上跑，
    留着的应用会搅局，所以改成退出 5。这里用假的启动器（起一个命令行像 DS-Bot 主进程、环境里带着这个 home 的 DS_BOT_HOME 的替身）、
    假的探针（worker 空闲、没有暂停的委派）和假的 close-browser（关掉 / 不关替身）把成功那条路走一遍。"""
    src = EVID / 'm15-wait-window-2026-12-09/scripts/settle-home.sh'
    root = tmp_path / 'x'
    m15, m3 = root / 'm15/scripts', root / 'm3-crash-recovery-2026-12-08/scripts'
    m15.mkdir(parents=True)
    m3.mkdir(parents=True)
    shutil.copyfile(src, m15 / 'settle-home.sh')
    (m3 / 'gui-up.sh').write_text('#!/usr/bin/env bash\n'
                                  'DS_BOT_HOME="$2/.ds-bot" setsid nohup bash -c \'exec -a "$FAKE_APP" bash -c "$STAND_IN"\' >/dev/null 2>&1 < /dev/null &\n'
                                  'echo "page: DS Bot file:///x/squashfs-root/resources/app/src/start/start.html"\n', encoding='utf-8')
    (m3 / 'crash-probe.mjs').write_text('const cmd = process.argv[3];\n'
                                        'process.stdout.write(cmd === "ready" ? JSON.stringify({chief: {id: "c"}, worker: "session-1"}) : cmd === "paused-count" ? "0" : "false");\n',
                                        encoding='utf-8')
    # 假的 close-browser.mjs：closes 时关掉替身。两点都是第一版踩过的：① .mjs 是 ESM，里面没有 require——第一版写了 require，
    # 脚本一启动就出错（输出被脚本丢掉，看不见），替身没被关掉，「应用已退出」那一支误报失败；② 替身要等自己的 bash 起来之后才写
    # PIDFILE，机器负载高的时候可能比前面几次 node 调用还慢，所以等到 PIDFILE 出来再关（最多 15 秒）。
    (m3 / 'close-browser.mjs').write_text('' if not closes else
                                          'import fs from "node:fs";\n'
                                          'const end = Date.now() + 15000;\n'
                                          'while (Date.now() < end) {\n'
                                          '  let pid = 0;\n'
                                          '  try { pid = Number(fs.readFileSync(process.env.PIDFILE, "utf8")) } catch (e) {}\n'
                                          '  if (pid > 0) { try { process.kill(pid, "SIGKILL") } catch (e) {} break }\n'
                                          '  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50);\n'
                                          '}\n', encoding='utf-8')
    home = tmp_path / 'home-fresh'
    home.mkdir()
    fake = fake_app_name(tmp_path)
    pidfile = tmp_path / 'standin.pid'
    env = {'PATH': os.environ['PATH'], 'HIVEBOT_REPO': str(REPO), 'FAKE_APP': fake,   # 清 Xvfb 的函数从仓库里取（第 32 轮）
           'STAND_IN': 'echo $$ > "$PIDFILE"; while :; do sleep 1; done', 'PIDFILE': str(pidfile),
           'SETTLE_CLOSE_WAIT': '2'}
    r = subprocess.run(['bash', str(m15 / 'settle-home.sh'), str(root), str(home)], env=env, capture_output=True, text=True, timeout=90)
    try:
        if closes:
            assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
            assert '安顿好了' in r.stdout and '应用和引擎=0 个' in r.stdout, r.stdout
        else:
            assert r.returncode == 5, (r.returncode, r.stdout, r.stderr)
            assert '安顿好了' in r.stdout and '应用和引擎=1 个' in r.stdout, r.stdout
            assert '还有 1 个应用或引擎没退' in r.stderr, r.stderr
    finally:
        for p in fake_app_pids(fake):      # 替身是我们起的：不管断言过没过都清掉
            os.kill(p, signal.SIGKILL)

