"""scripts/lib/verdict.sh：结论行与退出码的负向矩阵（真实子进程级）。

每一种「事情没做成」都必须是非零退出码，且不能出现 RESULT: PASS。
历史事故的形状各写一条：H-18（没跑完却按不通过数 0 打 PASS）、H-22（守卫拒绝后打 PASS）、
K-046（独立调查指出的四处：拒绝的退出码被改成 0、辅助程序异常没记失败、必需的分支没验到、没收尾却打 OK）。
"""
import os
import re
import shlex
import signal
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LIB = REPO / 'scripts' / 'lib' / 'verdict.sh'
E = 'work/p10-product-polish/evidence/'
MP = E + 'm1-main-path-2026-12-09/scripts/main-path-walk.sh'
CR = E + 'm3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh'
DM = 'scripts/demo/demo-run.sh'

# 已接入判定库的判据脚本。
MIGRATED = sorted([DM, MP, CR, "scripts/fault-injection.sh", "scripts/stored-key-walk.sh", "scripts/plugin-visibility-check.sh"])
# 还没接入的：每迁一份就从这里删一行（test_pending_list_matches_reality 会核对两边一致）。
PENDING = sorted([
    E + 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh',
    E + 'm6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh',
    E + 'm1-clean-install-2026-12-09/scripts/ac1-walk.sh',
    E + 'm1-version-gate-2026-12-08/scripts/version-gate-check.sh',
    E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh',
    E + 'm3-soak-20-2026-12-08/scripts/soak-20.sh',
    E + 'm3-a4-flake-2026-12-08/scripts/a4-flake-hunt.sh',
])


def write_case(tmp_path, body):
    case = tmp_path / 'case.sh'
    case.write_text('set -u\n. ' + shlex.quote(str(LIB)) + '\nverdict_init t\n' + body + '\n', encoding='utf-8')
    return case


def run(tmp_path, body):
    p = subprocess.run(['bash', str(write_case(tmp_path, body))], capture_output=True, text=True, timeout=30)
    return p.returncode, p.stdout + p.stderr


def result_lines(out):
    """"RESULT:" 出现在行里的任何位置都算（有的脚本在行首带 [时刻 T+秒]）。

    v_refuse 在 RESULT 行之前还会打一行 "REFUSED：…原因"，里面不含 RESULT:。
    """
    return [line for line in out.splitlines() if 'RESULT:' in line]


def assert_verdict(rc, out, want_rc, want_word):
    assert rc == want_rc, (rc, out)
    rs = result_lines(out)
    assert len(rs) == 1, rs
    assert ('RESULT: ' + want_word) in rs[0], rs[0]   # 行首可能带 [时刻 T+秒]（脚本用自己的 mark 打印）
    if want_word != 'PASS':
        assert 'RESULT: PASS' not in out, out


# ---------- 判定库本身 ----------

def test_pass_only_when_done_clean_and_zero(tmp_path):
    rc, out = run(tmp_path, 'v_ok a "第一步"\nv_require a\nv_done')
    assert_verdict(rc, out, 0, 'PASS')


def test_failure_after_done_is_fail(tmp_path):
    rc, out = run(tmp_path, 'v_ok a x\nv_fail - "文件没落盘"\nv_done')
    assert_verdict(rc, out, 1, 'FAIL (1)')


def test_ending_without_done_is_aborted(tmp_path):
    rc, out = run(tmp_path, 'v_ok a x')  # 典型：循环里 break 之后走到了文件末尾
    assert_verdict(rc, out, 4, 'ABORTED')


def test_unclassified_exit_is_aborted_not_zero(tmp_path):
    rc, out = run(tmp_path, 'v_ok a x\nexit 3')  # 没走 v_refuse 的退出：不能变成 0，也不冒充 3
    assert_verdict(rc, out, 4, 'ABORTED')


def test_refusal_keeps_its_code(tmp_path):
    for code in (2, 3, 5):
        rc, out = run(tmp_path, 'v_refuse %d "没有 key"' % code)
        assert_verdict(rc, out, code, 'REFUSED')
        assert ('退出码 %d' % code) in result_lines(out)[0]


def test_refusal_with_zero_is_made_nonzero(tmp_path):
    rc, out = run(tmp_path, 'v_refuse 0 "写错了"')
    assert_verdict(rc, out, 2, 'REFUSED')


def test_required_check_without_verdict_is_incomplete(tmp_path):
    body = ('v_require c8-busy c8-idle\nv_ok c8-idle "空下来后可用"\n'
            'v_note "c8-busy 这次没验到"\nv_done')
    rc, out = run(tmp_path, body)
    assert_verdict(rc, out, 1, 'INCOMPLETE')
    assert 'c8-busy' in result_lines(out)[0]
    assert 'c8-idle' not in result_lines(out)[0]


def test_helper_nonzero_without_fail_line_is_counted(tmp_path):
    # 辅助程序异常退出、输出里一行 FAIL 都没有
    body = ('python3 -c "import sys; sys.exit(1)" > /dev/null 2>&1; rc=$?\n'
            'v_rc mp $rc "会话证据脚本没有正常结束"\n'
            '[ "$rc" = 0 ] && v_ok mp "八项全过"\nv_done')
    rc, out = run(tmp_path, body)
    assert_verdict(rc, out, 1, 'FAIL (1)')
    assert '退出码 1' in out


def test_nonzero_exit_with_no_recorded_failure_is_fail(tmp_path):
    rc, out = run(tmp_path, 'v_done\nexit 7')
    assert_verdict(rc, out, 1, 'FAIL')


def test_set_e_death_is_aborted(tmp_path):
    rc, out = run(tmp_path, 'set -e\nfalse')
    assert_verdict(rc, out, 4, 'ABORTED')


def test_cleanup_hook_runs_once_and_result_prints_once(tmp_path):
    log = tmp_path / 'clean.log'
    body = ('c() { echo ran >> %s; }\nverdict_cleanup c\nv_ok a x\nv_done' % shlex.quote(str(log)))
    rc, out = run(tmp_path, body)
    assert_verdict(rc, out, 0, 'PASS')
    assert log.read_text(encoding='utf-8').splitlines() == ['ran']


def test_signal_is_aborted_and_hook_runs(tmp_path):
    log = tmp_path / 'clean.log'
    body = ('c() { echo ran >> %s; kill "$CHILD" 2>/dev/null; }\nverdict_cleanup c\n'
            'sleep 20 &\nCHILD=$!\nwait "$CHILD"\nv_done' % shlex.quote(str(log)))
    p = subprocess.Popen(['bash', str(write_case(tmp_path, body))], stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    time.sleep(0.6)
    p.send_signal(signal.SIGTERM)
    out = p.communicate(timeout=20)[0]
    assert_verdict(p.returncode, out, 4, 'ABORTED')
    assert 'SIGTERM' in result_lines(out)[0]
    assert log.read_text(encoding='utf-8').splitlines() == ['ran']


def test_sigkill_cannot_be_caught(tmp_path):
    # 边界如实写明：kill -9 时 trap 不运行——没有 RESULT 行、退出码 137。调用方要同时看「有没有 RESULT 行」。
    p = subprocess.Popen(['bash', str(write_case(tmp_path, 'sleep 20 &\nCHILD=$!\nwait "$CHILD"\nv_done'))],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(0.6)
    p.kill()
    out = p.communicate(timeout=20)[0]
    assert p.returncode < 0
    assert result_lines(out) == []


# ---------- 接入了判定库的脚本：不许再自己出结论 ----------

def code(t):
    # 只看代码行：整行注释，以及本仓库惯用的行尾注释（三个空格加 #）不算
    out = []
    for line in t.splitlines():
        s = line.strip()
        if s.startswith('#'):
            continue
        out.append(line.split('   #', 1)[0])
    return '\n'.join(out)


def read(rel):
    return (REPO / rel).read_text(encoding='utf-8')


def test_migrated_scripts_leave_the_verdict_to_the_library():
    for rel in MIGRATED:
        t = read(rel)
        assert 'scripts/lib/verdict.sh' in t, rel
        c = code(t)
        assert c.count('verdict_init ') == 1, rel
        # 收尾函数必须交给判定库：第 21 轮迁移崩溃恢复判据时漏了这一句，原来的 trap 被删掉，中止后界面留在了那里
        assert c.count('verdict_cleanup ') == 1, rel
        assert re.search(r'\btrap\b', c) is None, rel
        assert re.search(r'trap\s+[^\n]*EXIT', c) is None, rel
        assert re.search(r'\b(DONE|FAILS[A-Z_]*|ABORTED)\=', c) is None, rel
        assert re.search(r'exit\s+0\b', c) is None, rel
        printed = re.search(r'(echo|printf|mark|row|note)\b[^\n|&;]*RESULT: (PASS|FAIL|ABORTED|INCOMPLETE|REFUSED)', c)
        assert printed is None, (rel, printed and printed.group(0))


def test_pending_list_matches_reality():
    for rel in PENDING:
        assert 'scripts/lib/verdict.sh' not in code(read(rel)), rel + '：已经接入判定库，请从 PENDING 里删掉这一行'
    listed = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '--', 'scripts',
                             'work/p10-product-polish/evidence'], cwd=REPO, capture_output=True, text=True,
                            timeout=60, check=True).stdout.splitlines()
    users = sorted(f for f in listed if f.endswith('.sh') and '/scripts/lib/' not in f and 'verdict_init ' in code(read(f)))
    assert users == MIGRATED


# ---------- 真脚本的前提不成立路径（都停在守卫，什么都不启动） ----------

def guard_env(key=None):
    e = dict(os.environ)
    e.pop('DSH_LITELLM_API_KEY', None)
    for k in ('DSH_HOME', 'DSH_PROFILE', 'DSH_PROFILE_DIR', 'ELECTRON_RUN_AS_NODE'):
        e.pop(k, None)
    e['HIVEBOT_REPO'] = str(REPO)
    if key is not None:
        e['DSH_LITELLM_API_KEY'] = key
    return e


def guard(script, *args, key=None):
    p = subprocess.run(['bash', str(REPO / script), *args], cwd=REPO, capture_output=True, text=True,
                       timeout=120, env=guard_env(key))
    return p.returncode, p.stdout + p.stderr


def test_main_path_usage_error_is_nonzero_and_explains():
    for args in ((), ('a', 'b', 'c', 'd', 'e', 'f')):
        rc, out = guard(MP, *args)
        assert rc == 2, (rc, out)
        assert '用法' in out, out
        assert 'unbound variable' not in out, out
        assert_verdict(rc, out, 2, 'REFUSED')


def test_main_path_without_key_keeps_exit_code_3():
    rc, out = guard(MP, '/tmp/r21-nope-trial', '/tmp/r21-nope-home', ':95', '9335', '/tmp/r21-nope-out')
    assert rc == 3, (rc, out)
    assert_verdict(rc, out, 3, 'REFUSED')


def test_main_path_wrong_baseline_is_refused_not_passed():
    rc, out = guard(MP, '/tmp/r21-nope-trial', '/tmp/r21-nope-home', ':95', '9335', '/tmp/r21-nope-out', key='not-a-real-key')
    assert rc == 1, (rc, out)
    assert_verdict(rc, out, 1, 'REFUSED')


def test_crash_recovery_wrong_baseline_is_refused_not_passed():
    rc, out = guard(CR, '/tmp/r21-nope-trial', '/tmp/r21-nope-home', ':95', '9335', '/tmp/r21-nope-out', key='not-a-real-key')
    assert rc == 1, (rc, out)
    assert_verdict(rc, out, 1, 'REFUSED')


def test_missing_verdict_library_is_fatal_not_a_silent_continue(tmp_path):
    # 第 21 轮手工跑时踩到：判定库找不到，source 失败后脚本照样往下走，v_* 全部 command not found，
    # 守卫不生效，真的去起了界面。现在找不到就按前提不成立退出，什么都不启动。
    empty = tmp_path / 'empty-repo'
    empty.mkdir()
    args = ('/tmp/r21-nope-trial', '/tmp/r21-nope-home', ':95', '9335', '/tmp/r21-nope-out')
    for script in (MP, CR):
        env = guard_env('not-a-real-key')
        env['HIVEBOT_REPO'] = str(empty)
        p = subprocess.run(['bash', str(REPO / script), *args], cwd=REPO, capture_output=True, text=True,
                           timeout=120, env=env)
        out = p.stdout + p.stderr
        assert p.returncode == 2, (script, p.returncode, out)
        assert 'verdict.sh' in out or 'runtime.sh' in out, (script, out)
        assert result_lines(out) == [] and 'command not found' not in out, (script, out)


VERDICT_SCRIPTS = MIGRATED + [
    'work/p10-product-polish/evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh',
    'work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh',
    'work/p10-product-polish/evidence/m1-version-gate-2026-12-08/scripts/version-gate-check.sh',
    'work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh',
]


def test_every_verdict_script_stops_quickly_without_arguments():
    # 第 21 轮：version-gate-check.sh 不带参数时会带着空的试验目录继续跑 60 秒（建、删根目录下的路径）。
    # 任何判据脚本，参数不给够就必须很快停下、非零退出、不打出通过。
    import time
    for rel in VERDICT_SCRIPTS:
        t0 = time.monotonic()
        p = subprocess.run(['bash', str(REPO / rel)], cwd=REPO, capture_output=True, text=True, timeout=60,
                           env=guard_env(None))
        took = time.monotonic() - t0
        out = p.stdout + p.stderr
        assert p.returncode != 0, (rel, out)
        assert 'RESULT: PASS' not in out and 'Permission denied' not in out, (rel, out)
        assert took < 10, (rel, round(took, 1), out[-300:])


def test_the_walk_cleanup_does_not_wait_for_an_engine_that_is_not_its_own(tmp_path):
    # 第 37 轮（K-074）：全量测试和 20 单元同时跑。主路径走查不带参数、被拒之后，收尾等的是全机器当前用户的引擎——
    # 20 单元的引擎还在跑，它白等 40 秒、报「没退干净」。这个脚本自己没起过应用时，收尾不等任何引擎，也不动别人的。
    import os, shutil, signal, subprocess, time
    exe = tmp_path / 'node'
    shutil.copy('/bin/sleep', exe)
    decoy = subprocess.Popen(['bash', '-c', 'exec -a "$1" "$0" 30', str(exe), '/usr/bin/node resources/app/src/host.mjs'])
    try:
        lib = REPO / 'scripts/lib/engine-pids.sh'
        for _ in range(50):   # 替身要在 engine_pids 里出现，否则这条测试什么都没测
            seen = subprocess.run(['bash', '-c', '. "$1"; engine_pids', 't', str(lib)], capture_output=True, text=True).stdout.split()
            if str(decoy.pid) in seen:
                break
            time.sleep(0.2)
        assert str(decoy.pid) in seen, '替身没有被 engine_pids 认出来'
        t0 = time.monotonic()
        p = subprocess.run(['bash', str(REPO / MP)], cwd=REPO, capture_output=True, text=True, timeout=60, env=guard_env(None))
        took = time.monotonic() - t0
        out = p.stdout + p.stderr
        assert p.returncode != 0 and 'RESULT: PASS' not in out, out[-300:]
        assert took < 10, (round(took, 1), out[-300:])
        assert '没退干净' not in out, out[-300:]
        assert decoy.poll() is None, '走查的收尾动了一个不是它的引擎'
    finally:
        decoy.kill()
        decoy.wait()


def test_the_walk_cleanup_only_waits_for_what_it_started():
    # 写法：收尾里等进程的那一段，要在这个脚本起过应用（APP_UP = 1）时才走
    text = (REPO / MP).read_text(encoding='utf-8')
    body = text[text.index('cleanup() {'):text.index('. "$REPO/scripts/lib/verdict.sh"')]
    self_wait = body.index('wait_gone ||')
    guard = body.index('if [ "$APP_UP" = 1 ]; then')
    assert 0 <= guard < self_wait, body
    assert body.count('wait_gone ||') == 1, body


def test_the_walk_marks_the_app_as_up_right_after_starting_it():
    # 写法（第 37 轮只读审查存活的变异）：APP_UP=1 紧跟在启动那一行后面。挪到「等应用就绪」之后的话，
    # 应用起来了、却没等到就绪的那条路上，收尾会当成没起过应用，不去等它退出。
    text = (REPO / MP).read_text(encoding='utf-8')
    lines = text.split('\n')
    start = next(i for i, l in enumerate(lines) if 'setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT"' in l)
    assert lines[start + 1].strip() == 'APP_UP=1', lines[start:start + 2]
    ready = next(i for i, l in enumerate(lines) if 'hands ready 60000' in l)
    assert start + 1 < ready, (start, ready)
    assert sum(1 for l in lines if l.strip() == 'APP_UP=1') == 1


def _under_a_harness_whose_command_line_mentions_the_app(script):
    # 一个不是 bash 的祖先进程，命令行里带着应用解包目录的字样（跑测试的外壳、计时器、编辑器都会这样）
    prog = '"squashfs-root/dsbot"; import subprocess, sys; sys.exit(subprocess.call(["bash", sys.argv[1]]))'
    return ['python3', '-c', prog, str(REPO / script)]


PROCESS_FILES = [DM, MP, CR,
                E + 'm1-clean-install-2026-12-09/scripts/ac1-lib.sh',
                E + 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh']


def test_cleanup_does_not_mistake_the_harness_for_the_app():
    # 第 21 轮收尾时全量 pytest 偶发失败一次，查到的原因：跑测试的那条命令的命令行里带着「squashfs-root/dsbot」这几个字，
    # 崩溃恢复判据的收尾按「命令行里含有这几个字」数应用进程，把外壳数成了没退干净的应用：白等 20 秒，after-close 还报 app=1。
    # 主路径判据的收尾是同一种写法，白等 40 秒并打「没退干净」。认应用进程要看命令行的开头，不能看命令行里有没有这几个字。
    import time
    for rel, must in ((MP, None), (CR, 'after-close: app=0')):
        t0 = time.monotonic()
        p = subprocess.run(_under_a_harness_whose_command_line_mentions_the_app(rel), cwd=REPO, capture_output=True,
                           text=True, timeout=60, env=guard_env(None))
        took = time.monotonic() - t0
        out = p.stdout + p.stderr
        assert p.returncode == 2, (rel, p.returncode, out[-300:])
        assert took < 10, (rel, round(took, 1), out[-300:])
        assert '没退干净' not in out, (rel, out[-300:])
        if must:
            assert must in out, (rel, out[-300:])


def test_processes_are_recognised_by_the_start_of_their_command_line():
    # 认进程不许按「命令行里含有某段字」：外壳、计时器、编辑器的命令行里也可能有这段字（见上一条测试）。
    # 应用的命令行以 /…/squashfs-root/dsbot 开头，Xvfb 的以 Xvfb <显示号> 开头。
    for rel in PROCESS_FILES:
        for n, line in enumerate(code((REPO / rel).read_text(encoding='utf-8')).splitlines(), 1):
            if 'pgrep' in line and 'squashfs-root/dsbot' in line:
                assert '^/[^ ]*/squashfs-root/dsbot( |$)' in line, (rel, n, line)
            if 'pgrep' in line and 'Xvfb' in line:
                assert '^Xvfb ' in line, (rel, n, line)


def test_demo_run_refusals():
    rc, out = guard(DM)
    assert rc == 2 and '用法' in out, (rc, out)
    rc, out = guard(DM, '/tmp/r21-nope-run', '/tmp/r21-nope.AppImage')
    assert rc == 3, (rc, out)
    assert_verdict(rc, out, 3, 'REFUSED')
