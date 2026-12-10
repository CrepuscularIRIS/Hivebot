#!/usr/bin/env python3
'''第三次返修的测试侧（第二次整改复查草稿里的第 1、2、3 条）：先红。用法：python3 /tmp/r32-run/r3fix3-tests.py [--write]'''
import sys
sys.path.insert(0, '/tmp/r32-run')
from docpatch import patch, load
REPO = '/tmp/bot-wt/r32'
write = '--write' in sys.argv
T = 'scripts/tests/xvfb_reap_test.py'
Q = 'scripts/tests/fault_probe_quiet_test.py'
NL = chr(10)

OLD_NODE = r'''# 假的 node：记下每次调用；被当成 close-browser.mjs（或者最后一个参数是 close 的探针）调用时，替身应用就退出——像真的 Browser.close 那样
FAKE_NODE = '#!/usr/bin/env bash\n' \
            'echo "$*" >> "$FAKE_NODE_LOG"\n' \
            'case "$1" in *close-browser.mjs) kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null ;; esac\n' \
            'for a in "$@"; do last="$a"; done; if [ "$last" = close ]; then kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null; fi\n' \
            'exit 0\n'
'''
NEW_NODE = r'''# 假的 node：记下每次调用；被当成 close-browser.mjs（浏览器级的 Browser.close，不看有没有团队窗口页）调用时，替身应用就退出——像真的那样。
# 被当成探针、最后一个参数是 close 时也关替身；FAKE_NO_TEAM_PAGE 不空时像真的探针那样找不到团队窗口页（只开了壳窗口）：说 ERR no page、退出 3，什么都关不掉
FAKE_NODE = '#!/usr/bin/env bash\n' \
            'echo "$*" >> "$FAKE_NODE_LOG"\n' \
            'case "$1" in *close-browser.mjs) kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null ;; esac\n' \
            'for a in "$@"; do last="$a"; done\n' \
            'if [ "$last" = close ]; then if [ -n "$FAKE_NO_TEAM_PAGE" ]; then echo "ERR no page"; exit 3; fi; kill "$(cat "$FAKE_PIDFILE" 2>/dev/null)" 2>/dev/null; fi\n' \
            'exit 0\n'
'''
OLD_BODY = r'''def fi_body(s, tail, hang=0, start=False):
    """故障注入那份：两行 trap 原样，再接 tail（launch 是脚本自己的函数，替身应用由假启动器起）。start=True 时不等它跑完，返回进程。"""
    traps = trap_lines(FI)
    assert len(traps) == 2 and traps[0].startswith('trap on_exit EXIT') and 'exit 143' in traps[1], traps      # 收尾从调启动器之前就挂着；被打断时退出 143
    body = '\n'.join(traps + [tail]) + '\n'
    if start:
        return s.start([(FI, f) for f in FI_FUNCS], [], body, FI_ENV(s), launcher=True, hang=hang)
    r, calls = s.run([(FI, f) for f in FI_FUNCS], [], body, FI_ENV(s), launcher=True)
    return r, calls
'''
NEW_BODY = r'''def fi_body(s, tail, hang=0, start=False, team_page=True):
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
'''
OLD_WAIT = r'''    """故障注入：第一次启动器还在等团队窗口页时被打断——先关掉自己起的应用、停掉自己的转发，再清 Xvfb，退出 143（整改复查 N1）。"""
'''
NEW_WAIT = r'''    """故障注入：第一次启动器还在等团队窗口页时被打断——先关掉自己起的应用、停掉自己的转发，再清 Xvfb，退出 143（整改复查 N1）。
    这时团队窗口页还没有：探针的 close 找不到那一页（第二次整改复查第 1 条），收尾要换浏览器级的那条路才关得掉。"""
'''
OLD_CALL = r'''p = fi_body(s, 'launch "$T/no-such.env" gui-g0; echo "launcher returned"', hang=6, start=True)'''
NEW_CALL = r'''p = fi_body(s, 'launch "$T/no-such.env" gui-g0; echo "launcher returned"', hang=6, start=True, team_page=False)'''
ANCHOR_CLOSE = 'def test_the_fault_injection_check_closes_its_app_and_stops_its_proxy_when_it_is_cut_short(tmp_path):'
NEW_CLOSE_TEST = r'''def test_the_fault_injection_check_closes_its_app_before_the_team_window_page_exists(tmp_path):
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


'''
OLD_C = r'''# scripts/lib/verdict.sh 走不到那一行，由上面的写法检查守着）'''
NEW_C = r'''# scripts/lib/verdict.sh 走不到那一行：它那一行守卫由下面单独一条测试抽出来跑）'''
ANCHOR_LIB = 'def test_the_launcher_starts_its_xvfb_from_inside_the_checkout():'
NEW_GUARD_TEST = r'''def test_the_library_verdict_fault_injection_refuses_to_start_when_the_library_has_no_such_function(tmp_path):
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


'''
NEW_PINS = r'''def test_the_wait_quiet_branch_passes_its_argument_and_keeps_the_timeout_rule_as_written():
    """分支里那一行接线原样钉住（第二次整改复查第 3 条）：毫秒数 a1 要传给 waitQuietCommand、返回 4 才算等不到。上面那条测的是函数本身，
    把调用改成 waitQuietCommand(1) 时它照样过；探针要连着界面才能整份跑，这一行只能钉写法。"""
    src = PROBE.read_text(encoding='utf-8')
    branch = re.search(r"else if \(cmd === 'wait-quiet'\) \{\n((?:.*\n)*?)  \} else if", src)
    assert branch, '找不到 wait-quiet 那一支'
    code = [l for l in branch.group(1).splitlines() if l.strip() and not l.strip().startswith('//')]
    assert len(code) == 1, code
    assert re.fullmatch(r" {4}const r = await waitQuietCommand\(a1\); if \(r === 4\) \{ out = 'timeout'; process\.exitCode = 4 \} else out = r", code[0]), code[0]


def test_wait_quiet_command_binds_the_real_reading_clock_and_pause_unless_given():
    """默认值也钉住：不给的话用的是真的 evaluate（读界面）、Date.now、sleep。测试都显式给假的，所以把默认值换成假的不会有测试变红。"""
    src = arrow_source('waitQuietCommand')
    assert re.search(r"\(ms, \{ evaluate: ev = evaluate, now = Date\.now, pause = sleep \} = \{\}\) => \{", src), src[:200]
'''

patch(REPO, write, T, [(OLD_NODE, NEW_NODE), (OLD_BODY, NEW_BODY), (OLD_WAIT, NEW_WAIT), (OLD_CALL, NEW_CALL),
                      (ANCHOR_CLOSE, NEW_CLOSE_TEST + ANCHOR_CLOSE), (OLD_C, NEW_C), (ANCHOR_LIB, NEW_GUARD_TEST + ANCHOR_LIB)])
s = load(REPO, Q)
assert s.count('def test_the_wait_quiet_command_wires_the_reading_the_timeout_and_the_exit_code') == 1 and s.rstrip(NL).endswith('等不到'), s[-120:]
assert 'test_the_wait_quiet_branch_passes_its_argument' not in s
print('改 %s 末尾加两条' % Q)
if write:
    open(REPO + '/' + Q, 'w', encoding='utf-8').write(s.rstrip(NL) + NL + NL + NL + NEW_PINS + NL)
