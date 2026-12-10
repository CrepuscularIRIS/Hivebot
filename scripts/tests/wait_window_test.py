"""scripts/lib/wait-window.sh（K-053）：等 DS-Bot 的团队窗口页只认「type 是 page、url 以 http://127.0.0.1 开头」。"""
import os, pathlib, subprocess, time

REPO = pathlib.Path(__file__).resolve().parents[2]
LIB = REPO / 'scripts' / 'lib' / 'wait-window.sh'
STARTUP = '[{"type":"page","title":"DS Bot","url":"data:text/html,<html></html>","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/1"}]'
TEAM = ('[{"type":"page","title":"DS Bot","url":"data:text/html,<html></html>","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/1"},'
        '{"type":"page","title":"Chief — DS Bot","url":"http://127.0.0.1:34567/","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/page/2"}]')
ONLY_WEBVIEW = '[{"type":"webview","url":"http://127.0.0.1:1/","webSocketDebuggerUrl":"ws://127.0.0.1:9333/devtools/webview/1"}]'


def run(body, fn, *args, timeout=30):
    """body = 调试口的假应答；None = 没应答。返回 (退出码, 用时秒)。"""
    fake = REPO / 'scripts' / 'tests' / '_fake-curl.tmp.sh'
    fake.write_text('#!/usr/bin/env bash\n[ -n "${FAKE:-}" ] && cat "$FAKE"\n', encoding='utf-8')
    fake.chmod(0o755)
    data = REPO / 'scripts' / 'tests' / '_fake-list.tmp.json'
    if body is None:
        data.unlink(missing_ok=True)
    else:
        data.write_text(body, encoding='utf-8')
    env = dict(os.environ, WAIT_WINDOW_CURL=str(fake), FAKE=str(data))
    t0 = time.monotonic()
    r = subprocess.run(['bash', '-c', '. "$1"; "$2" "$3" "$4" "$5"', 'x', str(LIB), fn, '9333', str(args[0]) if args else '', str(args[1]) if len(args) > 1 else ''],
                       env=env, capture_output=True, text=True, timeout=timeout)
    fake.unlink(missing_ok=True); data.unlink(missing_ok=True)
    return r.returncode, time.monotonic() - t0, r.stderr


def test_the_startup_window_alone_is_not_the_team_window():
    # 启动窗口也是 type=page，地址是 data:；它的 webSocketDebuggerUrl 里也有 127.0.0.1 —— 旧的两种 grep 都会把它当成到了
    rc, _, err = run(STARTUP, 'window_page_ready')
    assert rc == 1, (rc, err)


def test_the_team_window_is_recognised_even_next_to_the_startup_window():
    rc, _, err = run(TEAM, 'window_page_ready')
    assert rc == 0, (rc, err)


def test_a_page_that_is_not_the_team_window_is_not_enough():
    rc, _, err = run(ONLY_WEBVIEW, 'window_page_ready')
    assert rc == 1, (rc, err)


def test_a_silent_debug_port_is_reported_as_such():
    rc, _, err = run(None, 'window_page_ready')
    assert rc == 2, (rc, err)


def test_wait_gives_up_after_the_limit_when_only_the_startup_window_shows():
    rc, secs, err = run(STARTUP, 'wait_window', '1.2', '0.3')
    assert rc == 1 and 1.2 <= secs < 6, (rc, secs, err)


def test_wait_returns_as_soon_as_the_team_window_is_there():
    rc, secs, err = run(TEAM, 'wait_window', '10', '0.3')
    assert rc == 0 and secs < 3, (rc, secs, err)


GUI_UP = [
    'work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/gui-up.sh',
    'work/p10-product-polish/evidence/m2-idle-look-2026-12-08/scripts/gui-up.sh',
    'work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/gui-up.sh',
    'work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-up.sh',
]


def test_every_window_launcher_waits_for_the_team_window_page_only():
    bad = []
    for rel in GUI_UP + ['work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh']:
        text = (REPO / rel).read_text(encoding='utf-8')
        code = [l for l in text.splitlines() if not l.lstrip().startswith('#')]
        body = chr(10).join(code)
        if 'wait_window ' not in body:
            bad.append((rel, '没有用 wait_window'))
        # 旧的两种宽条件不许再出现在代码行里
        if 'json/list' in body and ('grep -q \'"page"\'' in body or "grep -q '127.0.0.1'" in body):
            bad.append((rel, '还在用宽条件等窗口'))
        if 'sleep 3' in body:
            bad.append((rel, '靠固定 sleep 顶替等窗口'))
    assert bad == [], bad