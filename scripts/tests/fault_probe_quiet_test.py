"""故障注入判据的对照一步：先等整个 home 安静，再发对照消息（p10 第 32 轮，K-060）。

背景：2026-12-10 第 32 轮，在 25d390b6 上重跑入库的验收清单，第 10 步（故障注入）的对照没过。
会话记录：Chief 空下来之后判据发了「Reply with exactly the word PONG」，Chief 3.4 秒就回了 PONG（第 5 轮）；
可 worker 还在收上一份活，它刚空下来、回报就到了，Chief 紧接着开了第 6 轮（中间只隔 3 毫秒）向用户转述。
探针的 wait-reply 每秒读一次状态、引擎忙时读得更慢，没赶上第 5 轮结束的那个空档，把第 6 轮当成了回答。
根因是判据只等了 Chief 空闲，没等 worker 也空下来（fresh-boot 刚建好的 home 没安顿过，K-054）。

改法：探针加一条 wait-quiet（Chief 空闲、别的 Bot 也都没有在进行的一轮，连续两次读数都是），两份故障注入判据的对照一步都改用它。
这里不起 DS-Bot：探针里的两个纯函数抽出来用 node 跑；两份脚本查的是调用和分支的写法。
"""
import json
import pathlib
import re
import subprocess

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
E = REPO / 'work/p10-product-polish/evidence'
PROBE = E / 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs'
SCRIPTS = [REPO / 'scripts/fault-injection.sh', E / 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh']


def const_source(name):
    """探针里「const <名字> = …」那一行等号右边的内容（这些函数都写成一行，测试原样拿去跑）。"""
    m = re.search(r'^const %s = (.*)$' % name, PROBE.read_text(encoding='utf-8'), re.M)
    assert m, '探针里找不到一行写成的 %s' % name
    return m.group(1)


def arrow_source(name):
    """探针里「const <名字> = …」等号右边的内容：可以写好几行（到大括号配平为止；没有大括号的就一行）。"""
    lines = PROBE.read_text(encoding='utf-8').splitlines()
    a = [i for i, l in enumerate(lines) if l.startswith('const %s = ' % name)]
    assert len(a) == 1, ('探针里 const %s = 的定义不是正好一个' % name, a)
    depth, body = 0, []
    for l in lines[a[0]:]:
        body.append(l[len('const %s = ' % name):] if not body else l)     # 第一行去掉「const <名字> = 」
        depth += l.count('{') - l.count('}')
        if depth == 0 and ('{' not in body[0] or len(body) > 1):
            break
    return '\n'.join(body)


def run_wait_quiet(cases):
    """用假的读数、假的时钟驱动探针里的 waitQuiet（不读页面、不真等）。cases：[{states: […], ms}]（None = 这一次读不到）→ [{out, reads}]。"""
    code = '\n'.join('const %s = %s;' % (n, const_source(n)) for n in ('CHIEF', 'OTHERS', 'QUIET', 'sleep'))
    code += '\nconst waitQuiet = ' + arrow_source('waitQuiet') + ';'
    code += ('\nconst CASES = ' + json.dumps(cases) + ';\n;(async () => { const log = []; for (const c of CASES) { let i = 0, clock = 0;'
             '  const read = async () => { if (i >= c.states.length) throw new Error("读数用完了"); const v = c.states[i++]; if (v === null) throw new Error("读不到"); return v };'
             '  const out = await waitQuiet(read, c.ms, { now: () => (clock += 500), pause: async () => {} });'
             '  log.push({ out, reads: i }) } console.log(JSON.stringify(log)) })().catch(e => { console.error(String(e)); process.exit(5) })')
    r = subprocess.run(['node', '-e', code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def run_wait_quiet_command(cases):
    """用假的 evaluate、假的时钟驱动探针里 wait-quiet 这一支的接线（waitQuietCommand），不连调试口。
    cases：[{states: […], ms}]，states 是 "quiet"（每次读数都安静）或者一串读数 → [{out, code, expr}]（code 4 = 退出码 4；expr 是不是原样的 STATE）。"""
    code = '\n'.join('const %s = %s;' % (n, const_source(n)) for n in ('CHIEF', 'OTHERS', 'QUIET', 'sleep', 'STATE'))
    code += '\nconst waitQuiet = ' + arrow_source('waitQuiet') + ';'
    code += '\nconst waitQuietCommand = ' + arrow_source('waitQuietCommand') + ';'
    code += ('\nconst CASES = ' + json.dumps(cases) + ';\n;(async () => { const log = []; for (const c of CASES) { let i = 0, clock = 0, seen = [];'
             '  const ev = async expr => { seen.push(expr); if (c.states === "quiet") return ' + json.dumps(Q) + '; if (i >= c.states.length) throw new Error("读数用完了"); return c.states[i++] };'
             '  const out = await waitQuietCommand(c.ms, { evaluate: ev, now: () => (clock += 500), pause: async () => {} });'
             '  log.push({ out, code: out === 4 ? 4 : 0, expr: seen.length && seen.every(x => x === STATE) ? "state" : "other" }) } console.log(JSON.stringify(log)) })()'
             '.catch(e => { console.error(String(e)); process.exit(5) })')
    r = subprocess.run(['node', '-e', code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def node(fun, *args):
    """用 node 跑探针里的一个纯函数，参数是 Python 对象。"""
    # 三个函数一起放进去：OTHERS 用到 CHIEF
    code = '\n'.join('const %s = %s;' % (n, const_source(n)) for n in ('CHIEF', 'OTHERS', 'QUIET')) + '\nconsole.log(JSON.stringify(%s(%s)))' % (fun, ', '.join(json.dumps(a) for a in args))
    r = subprocess.run(['node', '-e', code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.fixture(scope='module')
def node_there():
    if subprocess.run(['sh', '-c', 'command -v node'], capture_output=True).returncode != 0:
        pytest.skip('这台机器上没有 node')


def sample_state(chief_act=None, worker_act=None):
    v = {'bots': [{'id': 'chief', 'name': 'Chief', 'sessionId': 's-chief', 'latestTurn': 4},
                  {'id': 'w', 'name': 'TEAM_TOOLS', 'sessionId': 's-w', 'latestTurn': 2}],
         'mainBotIds': ['chief'], 'activity': {}}
    if chief_act:
        v['activity']['s-chief'] = chief_act
    if worker_act:
        v['activity']['s-w'] = worker_act
    return v


def test_the_probe_still_parses_and_has_the_command(node_there):
    s = PROBE.read_text(encoding='utf-8')
    assert subprocess.run(['node', '--check', str(PROBE)], capture_output=True, text=True).returncode == 0
    assert "cmd === 'wait-quiet'" in s
    branch = s[s.index("cmd === 'wait-quiet'"):s.index("cmd === 'click-last'")]
    assert 'await waitQuietCommand(' in branch and 'process.exitCode = 4' in branch, 'wait-quiet 这一支要走 waitQuietCommand，等不到时退出码 4'
    wiring = arrow_source('waitQuietCommand')
    assert 'await waitQuiet(' in wiring and "=== 'timeout' ? 4 : out" in wiring, 'waitQuietCommand 要调 waitQuiet，等不到（timeout）时返回 4'
    loop = arrow_source('waitQuiet')
    assert 'QUIET(' in loop and 'calm >= 2' in loop and "'timeout'" in loop, 'waitQuiet 要用 QUIET 判断、连续两次读数才算、等不到就 timeout'


def test_the_state_reads_which_other_bots_are_busy(node_there):
    assert node('OTHERS', sample_state()) == []
    assert node('OTHERS', sample_state(worker_act='working')) == ['TEAM_TOOLS:working']
    # Chief 自己忙不列在「别的」里（它有自己的 act）；没有会话的条目、没有在进行的轮的不列
    assert node('OTHERS', sample_state(chief_act='thinking')) == []
    v = sample_state(worker_act='working'); v['bots'].append({'id': 'x', 'name': 'Ops', 'sessionId': 's-x', 'latestTurn': 0})
    assert node('OTHERS', v) == ['TEAM_TOOLS:working']
    v['bots'].append({'id': 'y', 'sessionId': 's-y'}); v['activity']['s-y'] = 'sending'
    assert node('OTHERS', v) == ['TEAM_TOOLS:working', 'y:sending']      # 没有名字的按 id 写


def test_the_state_expression_runs_on_its_own_in_the_page(node_there):
    """STATE 是送进页面里执行的字符串：页面里没有 CHIEF、OTHERS 这些名字，它必须自带定义。
    第一版只在 Node 里（三个函数都在）测过，页面上报 ReferenceError: CHIEF is not defined，整份判据等了 240 秒超时（2026-12-10 07:06）。"""
    src = const_source('STATE')
    v = sample_state(worker_act='working'); v['bots'][0]['preview'] = '刚才那句'; v['work'] = {'paused': [1]}
    # 探针文件里 CHIEF、OTHERS 定义在 STATE 的上一行，所以这里也先放进去；STATE 送进页面之后能不能独立执行，看的是它自己带不带这两个定义
    code = '\n'.join('const %s = %s;' % (n, const_source(n)) for n in ('CHIEF', 'OTHERS', 'QUIET')) + '\nconst STATE = %s;' % src
    # 在一个只有 fetch 的全新环境里执行这串文字——页面上就是这样：除了页面自己的东西，什么名字都没有。直接在本文件的作用域里 eval 的话，
    # 上面放进去的 CHIEF 会被它捡到，查不出「没带定义」。
    code += ('\nconst vm = require("node:vm");(async () => { const out = await vm.runInNewContext(STATE, { fetch: async () => ({ json: async () => ({ ok: true, value: %s }) }) });'
             ' console.log(JSON.stringify(out)) })().catch(e => { console.error(String(e)); process.exit(5) })') % json.dumps(v, ensure_ascii=False)
    r = subprocess.run(['node', '-e', code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == {'chief': 's-chief', 'turn': 4, 'act': '-', 'prev': '刚才那句', 'paused': 1, 'others': ['TEAM_TOOLS:working']}


def test_quiet_needs_the_chief_and_every_other_bot_idle(node_there):
    assert node('QUIET', {'act': '-', 'others': []}) is True
    assert node('QUIET', None) is False
    assert node('QUIET', {'act': 'working', 'others': []}) is False          # Chief 自己还在忙
    assert node('QUIET', {'act': '-', 'others': ['TEAM_TOOLS:working']}) is False   # worker 还没空下来——这次就是它
    assert node('QUIET', {'act': '-', 'paused': 2, 'others': []}) is True   # 暂停等人决定的委派不算「在进行的一轮」（G0 不看它）


Q, CW, WW = {'act': '-', 'others': []}, {'act': 'working', 'others': []}, {'act': '-', 'others': ['TEAM_TOOLS:working']}


def test_wait_quiet_needs_two_quiet_readings_in_a_row(node_there):
    """wait-quiet 的循环（waitQuiet）：连续两次安静才算，中间有一次不安静就重数；最后一次不安静的是谁就说谁；读不到算不安静、但不算「谁在忙」；
    一直不安静到时限就 timeout。只读审查把它改成「不安静之后不重数」，当时没有测试变红——这个循环从来没被执行过。"""
    cases = [  # (读数序列, 时限毫秒)
        ([Q, Q], 60000),
        ([CW, Q, Q], 60000),
        ([WW, Q, Q], 60000),
        ([Q, WW, Q, Q], 60000),       # 安静一次、worker 又忙一次、再安静两次：中间那次要重数（第四次的读数才算），也要说出来
        ([None, Q, Q], 60000),        # 读不到一次
        ([Q, None, Q, Q], 60000),
        ([CW, CW, CW, CW, CW], 0),
    ]
    got = run_wait_quiet([{'states': s, 'ms': ms} for s, ms in cases])
    reads = [g['reads'] for g in got]
    outs = [g['out'] for g in got]
    assert reads == [2, 3, 3, 4, 3, 4, 1], reads
    for i in (0, 4, 5):
        assert re.fullmatch(r'quiet [0-9]+\.[0-9]s', outs[i]), outs[i]           # 一开始就安静，或者中间只是读不到：不说谁在忙
    assert outs[1].startswith('busy(chief:working)->quiet ') and outs[2].startswith('busy(TEAM_TOOLS:working)->quiet '), outs
    assert outs[3].startswith('busy(TEAM_TOOLS:working)->quiet '), outs
    assert outs[6] == 'timeout', outs


@pytest.mark.parametrize('script', SCRIPTS, ids=lambda p: p.name)
def test_the_control_waits_for_a_quiet_home_before_it_sends_the_message(script):
    s = script.read_text(encoding='utf-8')
    wait = s.index('PROBE wait-quiet ')
    send = s.index('PROBE send "$CHIEF" "$MSG"')
    assert wait < send, '要先等 home 安静，再发对照消息'
    assert 'PROBE wait-idle 240000' not in s, '对照那一步还在等 Chief 空闲（不够，见文件头）'
    m = re.search(r'case "\$I" in (.*) ok "G0', s)
    assert m, '找不到 G0 的判断'
    pat = m.group(1)
    for out in ('quiet 0.0s', 'busy(TEAM_TOOLS:working)->quiet 12.3s', 'busy(chief:working)->quiet 3.0s'):
        r = subprocess.run(['bash', '-c', 'case "$1" in ' + pat + ' echo match;; *) echo no;; esac', 'bash', out], capture_output=True, text=True, timeout=20)
        assert r.stdout.strip() == 'match', (out, pat, r.stdout)
    for out in ('timeout', 'idle 3.1s'):      # 等不到；或者探针还是旧的（只会说 idle）——都不能当成空下来了
        r = subprocess.run(['bash', '-c', 'case "$1" in ' + pat + ' echo match;; *) echo no;; esac', 'bash', out], capture_output=True, text=True, timeout=20)
        assert r.stdout.strip() == 'no', (out, pat, r.stdout)



def test_the_wait_quiet_command_wires_the_reading_the_timeout_and_the_exit_code(node_there):
    """整改复查 N9：waitQuiet 本身有测试，可「命令这一支怎么接它」没有——把毫秒数换成 1、把读数换成恒返回安静，都没有测试变红。
    假时钟每读一次走 500 毫秒：毫秒数 1500 时第二次读数就安静（quiet 1.0s）；毫秒数 1 时第一次读数之后时间就到了（等不到，退出码 4）。"""
    r = run_wait_quiet_command([{'states': 'quiet', 'ms': '1500'}, {'states': 'quiet', 'ms': '1'}, {'states': [CW, CW, CW, CW], 'ms': '1500'}])
    assert r[0] == {'out': 'quiet 1.0s', 'code': 0, 'expr': 'state'}, r        # 用上了给的毫秒数，读的是原样的 STATE
    assert r[1] == {'out': 4, 'code': 4, 'expr': 'state'}, r                     # 毫秒数是 1：第一次读数之后时间就到了，等不到 → 返回 4（命令那一支据此退出码 4）
    assert r[2]['code'] == 4, r                                                # 读数一直不安静（读数真的是从 evaluate 来的）：等不到


def test_the_wait_quiet_branch_passes_its_argument_and_keeps_the_timeout_rule_as_written():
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

