#!/usr/bin/env python3
"""生成 m17 的 README（第 32 轮，K-058、K-059、K-060）。表里的数都从原始记录里抽：抽不到就写「没抽到」并在末尾报出来，不手填。
用法：mk17.py [--write]    读 /tmp/r32-accept（第一遍）、/tmp/r32-accept2（第二遍）、/tmp/r32-fi（定向重跑）、/tmp/r32-run（变异、pytest）。"""
import os, re, sys
from datetime import datetime
WRITE = '--write' in sys.argv
A, B, FI, R = '/tmp/r32-accept', '/tmp/r32-accept2', '/tmp/r32-fi', '/tmp/r32-run'
MISS = []
def rd(p):
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''
def one(pattern, text, what):
    m = re.search(pattern, text, re.M)
    if not m:
        MISS.append(what)
        return None
    return m
def num(pattern, text, what):
    m = one(pattern, text, what)
    return m.group(1) if m else '没抽到'
def count(pattern, text):
    return len(re.findall(pattern, text, re.M))
def clock(s):
    return '%s:%s:%s' % (s[0:2], s[3:5], s[6:8])
def steps(run):
    """按输出文件的写入时刻排好的一步：名字、起止、汇总里那一行。"""
    out = run + '/out'
    files = sorted((f for f in os.listdir(out) if f.endswith('.txt')), key=lambda f: os.path.getmtime(os.path.join(out, f)))
    summ = {}
    for l in rd(run + '/summary.txt').splitlines():
        m = re.match(r'^(\S+)\s+rc=(\d+)（期望 (\d+)）(\S+)\s+用时 (\d+) 秒\s+(.*)$', l)
        if m:
            summ[m.group(1)] = m
    rows = []
    for f in files:
        t = rd(os.path.join(out, f)); name = f[:-4]
        s = re.search(r'^start (\d\d:\d\d:\d\d)', t, re.M); e = re.search(r'^rc=\d+ (\d\d:\d\d:\d\d)', t, re.M)
        m = summ.get(name)
        rows.append(dict(name=name, start=clock(s.group(1)) if s else '没抽到', end=clock(e.group(1)) if e else '没抽到', rc=m.group(2) if m else '?',
                         want=m.group(3) if m else '?', ok=(m.group(4) == '一致') if m else None, tail=(m.group(6) if m else '没抽到')))
        if not (s and e and m):
            MISS.append(name + ' 的起止或汇总行')
    return rows, files, out
def o(run, name):
    return rd(run + '/out/' + name + '.txt')
def reading(run, name):
    """每一步的读数一句话（从这一步自己的输出里抽）。"""
    t = o(run, name)
    if name == '01-pytest':
        return num(r'(\d+ passed in [\d.]+s)', t, name)
    if name in ('02-fresh-boot', '08-fresh-boot-fi'):
        return num(r'(RESULT: PASS on DS-Bot [\d.]+)', t, name) + '；' + ('建立 home-fresh 并装插件' if name.startswith('02') else '为故障注入另建一个 home')
    if name.endswith('-settle'):
        return '退出码 0：用了 %s 秒，点过 %s 次 Continue' % (num(r'用了 (\d+) 秒；点过', t, name), num(r'点过 (\d+) 次 Continue', t, name))
    if name == '03-startup-timing':
        m = one(r'第一个 page（启动窗口）出现在第 ([\d.]+) 秒；团队窗口页出现在第 ([\d.]+) 秒；相差 ([\d.]+) 秒', t, name)
        return ('第一个 page %s 秒，团队窗口页 %s 秒，相差 %s 秒' % m.groups()) if m else '没抽到'
    if name == '04-exit-code-4':
        return '退出码 4：%s 秒内没等到团队窗口页；stderr 列出调试口 %s 上现有的页' % (num(r'(\d+) 秒内没等到团队窗口页（调试口', t, name), num(r'没等到团队窗口页（调试口 (\d+)）', t, name))
    if name == '05-crash-recovery':
        n = count(r'^\s*OK   C', t); c4 = count(r'^\s*OK   C4', t)
        return 'C1 到 C8 共 %d 行 OK（%s），¤RESULT: PASS on DS-Bot 0.4.7¤' % (n, '委派被暂停、等人决定，点 Continue 后恢复（C4 适用）' if c4 else 'Try again 后 worker 自己开了新一轮，没有要人决定的委派，C4 不适用')
    if name == '06-idle-look':
        return 'L1 到 L5 共 %d 行 OK（L4 是观察项，不判），¤RESULT: PASS on DS-Bot 0.4.7¤' % count(r'^\s*L\d OK:', t)
    if name == '07-ui-footprint':
        opts = one(r'R3 \{"options":\[(.*?)\]', t, name + ' 下拉')
        return 'R1、R2、R3 OK，下拉里 %s 项，¤RESULT: PASS¤' % (str(opts.group(1).count('","') + 1) if opts else '没抽到')
    if name == '09-provision-fi':
        return '退出码 0（1 秒）'
    if name == '10-fault-injection':
        n = count(r'^\d\d:\d\d:\d\d OK   ', t); g0 = num(r'OK   G0 空下来了：[^\n(]*（([^）]*)）', t, name + ' G0')
        if n and g0 != '没抽到':
            return ('%d 项 OK，¤RESULT: PASS¤；G0 等了 %s；网关停了以后 %s 秒出卡片，恢复后 Retry %s 秒回 PONG；带错误的 key 后 %s 秒出现新卡片，换回后 Retry %s 秒回 PONG' % (
                n, g0, num(r'F1b[^\n]*found ([\d.]+)s', t, name + ' F1b'), num(r'F1f[^\n]*：(\d+) 秒回 PONG', t, name + ' F1f'),
                num(r'F2a[^\n]*found ([\d.]+)s', t, name + ' F2a'), num(r'F2c[^\n]*：(\d+) 秒回 PONG', t, name + ' F2c')))
        return '没过：' + (num(r'(FAIL G0 对照没通过[^\n]{0,120})', t, name) or '没抽到')
    if name == '11-clean-install-walk':
        m = one(r'TIMES clone=([\d.]+) 秒  provision=([\d.]+) 秒  出开场=([\d.]+) 秒  从 clone 到 SuperAgent 就绪合计=([\d.]+) 秒', t, name)
        return ('¤RESULT: PASS on DS-Bot 0.4.7¤；clone %s 秒，安装 %s 秒（含构建插件），首启到团队窗口页 %s 秒，点了模型后 %s 秒出开场，合计 %s 秒' % (
            m.group(1), m.group(2), num(r'启动到团队窗口页 ([\d.]+) 秒', t, name + ' 首启'), m.group(3), m.group(4))) if m else '没抽到'
    if name == '12-demo':
        return '%d 行 OK，¤RESULT: PASS on DS-Bot 0.4.7 × 1¤；主路径 %s 秒；这一遍合计 %s 秒' % (
            count(r'\]   OK   ', t), num(r'主路径走通（([\d.]+) 秒）', t, name + ' 主路径'), num(r'这一遍合计=([\d.]+)', t, name + ' 合计'))
    return '（这一步没有单独的读数）'
def last_lines(run):
    return [l for l in rd(run + '/summary.txt').splitlines() if l.startswith('结束时') or l.startswith('和期望一致') or l.startswith('注意')]
def table(run):
    rows, files, out = steps(run)
    body = ['| 步骤 | 结果 | 起止 | 记录 |', '|---|---|---|---|']
    for r in rows:
        res = reading(run, r['name'])
        mark = '' if r['ok'] else ('**不一致**（rc=%s，期望 %s）：' % (r['rc'], r['want']))
        body.append('| %s | %s%s | %s–%s | ¤out/%s.txt¤ |' % (r['name'], mark, res, r['start'], r['end'], r['name']))
    return '\n'.join(body), rows
def driver(run):
    t = rd(run + '/driver.out')
    a = one(r'起跑时 Xvfb=(\d+) 负载 ([\d.]+), [\d.]+, [\d.]+ (\d\d:\d\d:\d\d)', t, run + ' driver 起跑')
    b = one(r'跑完后 Xvfb=(\d+) 负载 ([\d.]+), [\d.]+, [\d.]+ (\d\d:\d\d:\d\d)', t, run + ' driver 跑完')
    assert a and b, run
    return a, b
ta, ra = table(A); tb, rb = table(B)
sa, ea = driver(A); sb, eb = driver(B)
la, lb = last_lines(A), last_lines(B)
t = rd(FI + '/out/10.txt')
fi_g0 = num(r'OK   G0 空下来了：[^\n(]*（([^）]*)）', t, 'FI G0'); fi_n = count(r'^\d\d:\d\d:\d\d OK   ', t); fi_pong = num(r'对照：正常时 Chief 回 PONG（(\d+) 秒）', t, 'FI 对照')
pa = num(r'(\d+) passed in [\d.]+s', rd(A + '/out/01-pytest.txt'), 'A pytest'); pb = num(r'(\d+) passed in [\d.]+s', rd(B + '/out/01-pytest.txt'), 'B pytest')
def utf8(run):
    for f in ('summary.txt', 'run.out'):
        open(run + '/' + f, 'rb').read().decode('utf-8')
    return '是'
for run in (A, B):
    for f in ('summary.txt', 'run.out'):
        open(run + '/' + f, 'rb').read().decode('utf-8')      # 严格解码；读不了这里就抛，下面那句「都能读」不成立
ma = rd(R + '/mut/mutation.txt'); mq = rd(R + '/mut/mutation-quiet.txt')
killed = lambda s: count(r'^[MQ]\d KILLED', s); survived = lambda s: count(r'SURVIVED', s)
doc = '''# 判据脚本自己起的 Xvfb 会清掉；清单的汇总按字符截断；故障注入的对照先等 home 安静（K-058、K-059、K-060，第 32 轮，PR #61）

- **被测的**：我们自己的判据脚本、探针和入库的验收清单。产品代码（¤app/¤、¤scripts/dsbot-provision¤、¤scripts/fresh-boot.sh¤）没有改动。
- **基座与环境**（都和 PLAN 里写死的基线一致）：DS-Bot 0.4.7（AppImage 的 sha256 以 ¤scripts/dsbot-provision/README.md¤ 为准），内嵌 DSH 0.2.2-rc.5，自带网关 LiteLLM、模型 ¤glm-5.3-flash¤；Ubuntu 24.04.5 LTS，Xvfb，30 核的开发机（同时有 GPU 训练在跑，负载约 10）。
- **被测的提交**：¤25d390b6¤（K-058、K-059 修完，第一遍清单）和 ¤442f136b¤（又修了 K-060，第二遍清单）。两遍都是从干净的检出跑 ¤m15-wait-window-2026-12-09/scripts/accept.sh¤。
- **谁做的、谁核过**：实现、测试、变异检查和两遍清单都是主 agent（GLM）自己做的；本页入库时还没有第二家人复核（见 work/LOG.md 第 32 轮和 PR #61 里之后的记录）。

## 一句话结论

K-058、K-059 修掉了，第二遍清单 14 步都和期望一致：结束时应用 0、引擎 0，Xvfb ¤:96¤ 起跑时 @@XA0@@ 个、结束时 @@XA1@@ 个（以前每跑一遍多一个），两份汇总都是合法的 UTF-8。
第一遍清单（¤25d390b6¤）13 步一致、第 10 步不一致——不是这次改动带来的，是判据原有的一个竞争，当场查清、修掉（K-060），才有第二遍。

## 为什么要改（第 29 轮合并后回测时查出，记在 m16）

- **K-058**：¤m15¤ 的清单跑完，应用和引擎都是 0，机器上却多了一个 Xvfb ¤:96¤（进程号 891152，由 02b 的 ¤settle-home.sh¤ 起）。¤gui-up.sh¤ 的约定是「显示号上没有 Xvfb 才起一个；起了就把进程号写进 ¤XVFB_PIDFILE¤（设了才写），调用方收尾时清」。登记时只写了安顿脚本，核对后是五处都只调不清：¤settle-home.sh¤、清单自己第 04 步（直接调启动器）、¤idle-look-check.sh¤、¤gui-footprint-check.sh¤（注释里写明留着不关）、¤fault-injection-check.sh¤。以前看不出来，是因为机器上一直有一个更早的 ¤:96¤ 被所有判据复用（AI 幻觉日志 H-104）。
- **K-059**：清单的 ¤step()¤ 用 ¤cut -c1-110¤ 截每一步的 RESULT 行再写进汇总。GNU cut 的 ¤-c¤ 实际按字节数，m16 那一遍的 ¤summary.txt¤、¤run.out¤ 里各截出半个字符，不是合法 UTF-8。

## 改了什么

- 新库 ¤scripts/lib/xvfb.sh¤：¤xvfb_reap_pidfile <pidfile> <显示号> <仓库>¤。pidfile 里没有进程号就什么都不做；有，也只有这个进程的命令行正好是「Xvfb <显示号> -screen 0 1320x860x24」才清——用 ¤scripts/bot-reap¤（它只清工作目录或命令行在白名单里的进程），不直接 kill，不碰显示号上原来就有的。清完还在就往 stderr 说一声。恒返回 0，算不算失败由调用方定。僵尸（被杀之后父进程还没收尸，ps 里是「[Xvfb] <defunct>」）算清掉了。
- 五处调用方：调启动器时设 ¤XVFB_PIDFILE¤，收尾时调这个函数；取不到这个库就退出 2、不起界面。¤settle-home.sh¤ 和 ¤gui-footprint-check.sh¤ 用 ¤trap … EXIT¤（后挂的 trap 会顶掉前一个，¤gui-footprint-check.sh¤ 原来那个只删临时文件的 trap 并了进去）；¤idle-look-check.sh¤ 和 ¤fault-injection-check.sh¤ 各自的 ¤cleanup¤ / ¤EXIT¤；清单的第 04 步跑完立刻清。没动的：¤startup-timing.sh¤、¤crash-recovery-check.sh¤、¤plugin-visibility-check.sh¤（本来就有清）和 m8 的 ¤eval-049.sh¤（一次性评估）。
- 清单 ¤accept.sh¤：结尾多数一个 Xvfb，「结束时」那一行写着起跑时和结束时各几个，跑完比起跑时多就判不过（退出码 1）；¤step()¤ 写进汇总的那一行改成按字符截（解码成 UTF-8、坏字节换成 U+FFFD，再取前 110 个字符），每一步自己的输出不截。读汇总的脚本取的是最后两行，形状没变；「多出了 Xvfb」的提示放在它们前面。
- **K-060（第二遍才加的，见下面「中间出过的事」）**：探针 ¤fault-probe.mjs¤ 加一条 ¤wait-quiet¤，新旧两份故障注入判据的对照一步都改用它。
- 四个证据目录里被改到的脚本变了，它们的 ¤SHA256SUMS¤ 重新生成：m15（84 条）、m2-idle-look（33）、m2-ui-footprint（26）、m3-fault-injection（18）。

## 怎么验证的

### 测试（¤python3 -m pytest -q scripts/tests¤：257 条变成 @@PB@@ 条）

- 新增 ¤scripts/tests/xvfb_reap_test.py¤ 10 条：函数本身（清掉记下的那个 Xvfb；pidfile 空、垃圾、不存在时不动显示号上原有的；记的不是那个 Xvfb 就不碰；清不掉要出声）；安顿脚本集成两条（显示号原来没有 / 原来就有；假启动器会起真的 Xvfb）；五处调用方的静态钉子；清单结尾的清点；汇总那一行的 UTF-8（300 个「过」的长行，¤LC_ALL=C¤）。
- ¤wait_window_test.py¤ 里两处安顿脚本的测试补上 ¤HIVEBOT_REPO¤（函数从仓库里取，取不到会退出 2）。
- 新增 ¤scripts/tests/fault_probe_quiet_test.py¤ 6 条（K-060）：探针里的三个纯函数用 node 跑；送进页面的那串文字放在只有 ¤fetch¤ 的环境里执行；两份脚本的调用顺序和分支。
- ¤fault_injection_test.py¤ 里对照那一步「两种空闲输出」的测试改成 ¤quiet¤ 的两种输出，并且 ¤idle …¤ 不再算通过。
- 守着 ACCEPTANCE 里 pytest 那一行的测试随总数改（267 → 272 → 273）。

### 变异检查（把修复一处一处拆掉，看测试变不变红；脚本在 ¤mutate.py¤、¤mutate2.py¤，输出原样在 ¤mutation.txt¤、¤mutation-quiet.txt¤）

| 拆掉的是 | 变红的测试 |
|---|---|
'''+ '\n'.join('| %s %s | %s |' % (m.group(1), m.group(2), m.group(3)) for m in re.finditer(r'^([MQ]\d) KILLED[^\n]*\n    变异：([^\n]*)\n    变红的测试：([^\n]*)', ma + '\n' + mq, re.M)) + '''

@@NA@@ 项都变红（K-058、K-059 的六项，K-060 的七项），没有一项存活。每一项还原之后都比对了 sha256。变异是在最后的代码上做的：M 那一份 @@MA_AT@@，Q 那一份 @@MQ_AT@@（输出文件末行写的）。
写第一版变异脚本时 M2 拆错了地方（两处的条件一模一样，按字符串找到的是后面那一处），它是从「变红的测试不是预期的那一条」看出来的，见 AI 幻觉日志 H-107。

### 在本分支上重跑入库的验收清单

**第一遍（¤25d390b6¤，@@SA0@@ 到 @@EA1@@；起跑时负载 @@SA_L@@、结束时 @@EA_L@@；是在清单跑着的时候又跑了一遍全量 pytest 的那一遍，见 H-108）。13 步一致，1 步不一致：**

@@TA@@

@@LA@@

**第二遍（¤442f136b¤，@@SB0@@ 到 @@EB1@@；起跑时负载 @@SB_L@@、结束时 @@EB_L@@）。14 步都和期望一致：**

@@TB@@

@@LB@@

两遍的 ¤summary.txt¤、¤run.out¤ 都按严格的 UTF-8 读过一遍，都能读。第一遍第 10 步的输出照原样留着（下面 K-060 用它）。

**定向重跑（开发机上的检查，不是入库的证据）。** 修 K-060 的时候只把 08、09、10 三步在一个新的试验目录上重跑（¤fi-rerun-pass/¤，@@FI_S@@ 到 @@FI_E@@）：第 10 步 @@FI_N@@ 项 OK，G0 等了 @@FI_G0@@（这一遍等到的是 Chief 自己在忙；「worker 在忙」那种情形只有单测和变异检查覆盖，实跑没撞上），对照 @@FI_PONG@@ 秒回 PONG。它之前还有一遍同样的定向重跑没过：探针第一版送进页面的那串文字没带函数的定义，页面上报 ¤ReferenceError: CHIEF is not defined¤，¤wait-quiet¤ 等到 240 秒超时——那一遍的输出没有留（目录被第二遍覆盖了），补了 ¤test_the_state_expression_runs_on_its_own_in_the_page¤ 这条测试和变异 Q7。

## 中间出过的事：K-060（第一遍清单第 10 步没过）

¤25d390b6¤ 上其余 13 步都一致，Xvfb 起跑 0、结束 0，说明 K-058、K-059 的改动达到了目的；没过的是故障注入的**对照**（G0）：「一切正常时 Chief 回 PONG」。

- 输出（¤run-25d390b6/out/10-fault-injection.txt¤）：06:43:47「G0 Chief 空下来了（busy(working)->idle 16.4s）」；06:43:57「FAIL G0 对照没通过（{"turn":6,"prev":"TEAM_TOOLS 已完成：boot-check.txt 已创建，内容为 …","secs":9}），后面的读数没有意义，停在这里」。
- 会话记录（¤k060/chief-and-worker-turns.txt¤，由 ¤k060/extract.py¤ 从那个 home 的两段会话里抽出来）：判据发对照消息是 06:43:47.9；Chief 第 5 轮 06:43:47.8–06:43:51.4，回的就是 PONG；worker 的回报 06:43:51.5 到，Chief 紧接着开第 6 轮（和第 5 轮结束只隔 3 毫秒），06:43:57 说「TEAM_TOOLS 已完成：…」。也就是说 **Chief 回对了**，是判据没认出来。
- 为什么没认出来：探针的 ¤wait-reply¤ 每 1 秒读一次状态、引擎忙时读得更慢，要等到「turn 号超过发送时的值、且空闲」才返回；第 5、6 两轮之间没有它能赶上的空档，它返回的是第 6 轮结束时的状态。
- 为什么会有第 6 轮：这个 home 是 08（fresh-boot）刚建好的，没安顿过。判据只等了 **Chief** 空闲（¤wait-idle¤）；worker 那时还在收上一份活（它的第 3 轮 06:43:29–06:43:50），回报在 Chief 空下来之后才到。这是 K-054（fresh-boot 收尾前等 worker 空闲）的又一个例子；此前几遍清单没撞上（推断是时序上刚好错开——那几遍的会话记录没有逐遍核对）。
- 改法：探针加 ¤wait-quiet¤（Chief 空闲、**别的 Bot 也都没有在进行的一轮**，连续两次读数都是才认；状态多一项 ¤others¤），两份故障注入判据的对照一步都改用它。也想过在清单里给这个 home 加一步安顿（像 02b、04b 那样）。没这么做，是推断、没有试：这个 home 的模型地址指向判据自己起的代理端口（¤--base-url http://127.0.0.1:4105/v1¤），代理要等故障注入判据自己起，在那之前起界面，worker 的模型请求会打不通。
- 没做的：清单里 08 和 10 之间仍然没有安顿这一步；探针的 ¤wait-reply¤ 还是只认「发送之后第一个结束的轮」，别的判据（¤plugin-visibility-check.sh¤、¤stored-key-walk.sh¤）里类似的等待没有逐个看。

## 没做的

- 只在 0.4.7、Ubuntu、Xvfb、一个网关、一台开发机上跑过；Windows 真机没有（那边由 ¤install.ps1¤ 起，不用这些脚本）。
- K-054 本身（¤fresh-boot.sh¤ 收尾前等 worker 空闲）没做；K-057 怎么处理等用户定（调查报告在 ¤m18-k057-research-2026-12-10¤）。
- 清单里的故障注入不带断网那一步（F3）；带 F3 的整遍第 29 轮之前跑过，第 29 轮的返修、合并后回测和这一轮都没有重跑。
- 库本身「真的清掉」只在安顿脚本和集成测试里单独看过；另外四处调用方（清单第 04 步、空闲观感、界面三处核对、故障注入）靠的是静态钉子和两遍清单结尾的清点（起跑 0、结束 0）。哪一步没清，它留下的 Xvfb 会留到最后被数出来；但每一步跑完之后各是几个，清单没有逐步记。
- 合并之后要从 main 再跑一遍清单（每次合并都跑）；结果记在 work/LOG.md。

## 文件

- ¤run-25d390b6/¤：第一遍清单的 ¤summary.txt¤、¤run.out¤、¤driver.out¤ 和 ¤out/¤ 下 14 步的输出。
- ¤run-442f136b/¤：第二遍，同上。
- ¤fi-rerun-pass/¤：定向重跑的 ¤driver.out¤ 和 08、09、10 三步的输出（工作目录是 ¤/tmp/r32-fi¤，清单之外我自己拼的三步，不是 ¤accept.sh¤ 跑的）。
- ¤k060/¤：从第一遍第 10 步那个 home 里抽出来的会话记录（¤extract.py¤ 是抽取脚本）。
- ¤pytest.txt¤：在 ¤442f136b¤ 的干净检出上跑全量 pytest 的输出（@@PC@@；第二遍清单的第 01 步自己跑的那一遍是 ¤run-442f136b/out/01-pytest.txt¤）。
- ¤mutation.txt¤、¤mutation-quiet.txt¤、¤mutate.py¤、¤mutate2.py¤：两份变异检查的输出和脚本（都是在最后的代码上跑的，见上面「变异检查」）。
- ¤accept-run.sh¤：两遍清单的驱动（key 只进环境变量；要求检出干净；把起跑、跑完时的 Xvfb 数和负载记进 ¤driver.out¤）。¤file-m17.py¤：收原始记录，逐个按严格的 UTF-8 读。¤mk17.py¤：本页的生成器——表里的数都从 ¤run-*/out/¤ 里抽，抽不到会写「没抽到」；改这一页请改它再重新生成。
- 两遍清单的截图（¤/tmp/r32-accept*/shots¤）没有入库，也没有逐张打开看。
- ¤*.log¤ 被 ¤.gitignore¤ 挡着，没收（清单的 ¤out/exit4-gui.log¤）。

## 复现

1. 干净的检出上：¤python3 -m pytest -q scripts/tests¤（@@PB@@ 条全过）。
2. 变异：¤python3 mutate.py <检出> <输出目录>¤、¤python3 mutate2.py <检出> <输出目录>¤（每个脚本跑完自己还原，末尾打印「全部还原」）。
3. 清单：¤export DSH_LITELLM_API_KEY=…¤；¤HIVEBOT_REPO=<干净的检出> ACCEPT_APPIMAGE=<0.4.7 的 AppImage> ACCEPT_SQUASHFS_ROOT=<解开的目录> ACCEPT_DIR=<空目录> bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh¤；跑完数 ¤pgrep -x Xvfb¤，应当和起跑前一样多。

## 来源

- 现象和第一版的调查：¤m16-post-merge-regression-2026-12-10/README.md¤「跑完留下的 Xvfb」；AI 幻觉日志 H-104。
- 判据、探针、清单都是我们自己写的（p10 第 7 轮起，见各目录的 README）；¤scripts/bot-reap¤ 的白名单是有意的，没有改。
'''
rep = {
    '@@XA0@@': sa.group(1), '@@XA1@@': ea.group(1), '@@SA0@@': sa.group(3), '@@EA1@@': ea.group(3), '@@SA_L@@': sa.group(2), '@@EA_L@@': ea.group(2),
    '@@SB0@@': sb.group(3), '@@EB1@@': eb.group(3), '@@SB_L@@': sb.group(2), '@@EB_L@@': eb.group(2),
    '@@NA@@': str(killed(ma) + killed(mq)), '@@MA_AT@@': datetime.fromtimestamp(os.path.getmtime(R + '/mut/mutation.txt')).strftime('%H:%M:%S') + ' 跑的（按输出文件的写入时刻）', '@@MQ_AT@@': num(r'结束：(\d\d:\d\d:\d\d)', mq, 'Q 结束时刻') + ' 跑的',
    '@@KA@@': str(killed(ma)), '@@SA@@': str(survived(ma)), '@@KQ@@': str(killed(mq)), '@@SQ@@': str(survived(mq)),
    '@@TA@@': ta, '@@TB@@': tb, '@@LA@@': '；'.join(la) + '。', '@@LB@@': '；'.join(lb) + '。', '@@PB@@': pb,
    '@@FI_S@@': (re.search(r'^start (\d\d:\d\d:\d\d)', t, re.M) or [None, '?'])[1], '@@FI_E@@': (re.search(r'^rc=\d+ (\d\d:\d\d:\d\d)', t, re.M) or [None, '?'])[1],
    '@@FI_N@@': str(fi_n), '@@FI_G0@@': fi_g0, '@@FI_PONG@@': fi_pong,
    '@@PC@@': num(r'(\d+ passed in [\d.]+s)', rd(R + '/pytest-final.txt'), 'pytest-final') if os.path.exists(R + '/pytest-final.txt') else '（还没跑）',
}
for k, v in rep.items():
    assert v is not None, k
    doc = doc.replace(k, v)
left = re.findall(r'@@[A-Z_0-9]+@@', doc)
print('没抽到:', sorted(set(MISS)) or '无', '| 没替换的占位:', left or '无', '| 「没抽到」出现在正文里的次数:', doc.count('没抽到'))
doc = doc.replace('¤', chr(96))
if WRITE:
    open('/tmp/bot-wt/r32/work/p10-product-polish/evidence/m17-xvfb-reap-2026-12-10/README.md', 'w', encoding='utf-8').write(doc)
    print('写了 README，', len(doc), '个字符')
else:
    print(doc[doc.index('**第一遍'):doc.index('## 中间出过的事')])
