"""scripts/lib/wait-window.sh（K-053）：等 DS-Bot 的团队窗口页只认「type 是 page、地址是 http://127.0.0.1[:端口]/」。

为什么要测这么多：第 29 轮独立审查指出第一版测试的盲区——静态检查只按拼写找（`wait_window` 只出现在一句 echo 里也算过）、
假的取清单命令不看地址、真实 curl 那一支没有用例、没有「先只有启动窗口、过一会儿团队窗口页才出现」的转换用例、
库找不到时启动器照样往下起界面却没有任何测试拦。"""
import http.server
import os
import pathlib
import re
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
STARTUP_URL = 'file:///tmp/bot-demo-047/squashfs-root/resources/app/dist/index.html'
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
    r = subprocess.run(['bash', str(REPO / rel), str(tmp_path / 'trial'), str(tmp_path / 'h'), ':99', '9337', str(tmp_path / 'gui.log')],
                       env=env, capture_output=True, text=True, timeout=60)
    left = subprocess.run(['pgrep', '-f', '^Xvfb :99( |$)'], capture_output=True, text=True).stdout.split()
    for p in left:
        os.kill(int(p), signal.SIGTERM)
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
