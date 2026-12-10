#!/usr/bin/env python3
'''第 32 轮第三版文档补丁：整改复查（PR #61）11 条的返修。分两段：
  --stage 1  提交之前：改各文档的说法，追加「整改复查与返修」小节（带第三遍清单的读数表）。
  --stage 2  在那个提交上重跑清单之后：把留待补记的地方换成第四遍的读数（值读 r3docs-values-2.json）。
每个地方是一个（旧、第一段的模板、第二段的模板）；模板里的 @@键@@ 用那一段的值填，波浪号写代码。--stage 2 时「旧」就是第一段填好的模板。
用法：python3 /tmp/r32-run/r3fix-docs3.py [--stage 2] [--write]'''
import json, re, sys
sys.path.insert(0, '/tmp/r32-run')
from docpatch import load

REPO = '/tmp/bot-wt/r32'
stage = 2 if '--stage' in sys.argv else 1      # 第一版的写法是 '--stage 2' in sys.argv（要求它是一个参数），照用法写却跑成了第 1 段
write = '--write' in sys.argv
BT, NL = chr(96), chr(10)
V1 = json.load(open('/tmp/r32-run/r3docs-values-1.json', encoding='utf-8'))
V2 = json.load(open('/tmp/r32-run/r3docs-values-2.json', encoding='utf-8')) if stage == 2 else {}
KI = 'docs/product/KNOWN-ISSUES.md'
ACC = 'docs/product/ACCEPTANCE.md'
PLAN = 'work/p10-product-polish/PLAN.md'
RN = 'docs-public/RELEASE-NOTES.md'
HALL = 'docs/product/AI-HALLUCINATION-LOG.md'
M17 = 'work/p10-product-polish/evidence/m17-xvfb-reap-2026-12-10/README.md'
LOG = 'work/LOG.md'
done = []

def fill(s, V):
    def sub(m):
        k = m.group(1)
        assert k in V, '没有这个键：' + k
        return V[k]
    return re.sub(r'@@([A-Z_0-9]+)@@', sub, s)

def rep(s, old, new, want=1):
    assert s.count(old) == want, (s.count(old), want, old[:70])
    return s.replace(old, new)

def site(s, old0, t1, t2=None):
    a = fill(t1, V1).replace('~', BT)
    if stage == 1:
        return rep(s, old0.replace('~', BT), a)
    return rep(s, a, fill(t2 if t2 is not None else t1, V2).replace('~', BT))

def once(s, old, new, V=None):
    if stage == 2:
        return s
    V = V1 if V is None else V
    return rep(s, fill(old, V).replace('~', BT), fill(new, V).replace('~', BT))

def unsw(s, name):
    lines = s.split(NL)
    n = 0
    for i in range(len(lines)):
        new, k = re.subn(r'~([^~\n]{1,200}?)~', lambda m: BT + m.group(1) + BT, lines[i])
        if k:
            n += k
            lines[i] = new
    print('  波浪号换回反引号：%s %d 处' % (name, n))
    assert n, name
    return NL.join(lines)

def save(rel, s, old):
    if s != old:
        print('改 ' + rel)
        done.append(rel)
        if write:
            open(REPO + '/' + rel, 'w', encoding='utf-8').write(s)

SEC_M17 = open('/tmp/r32-run/m17-recheck-section.md', encoding='utf-8').read().strip(NL)
SEC_LOG = open('/tmp/r32-run/log-recheck-section.md', encoding='utf-8').read().strip(NL)

# ---------- 已知缺陷清单 ----------
s0 = s = load(REPO, KI)
s = once(s, 'PR #61 只读审查的 14 条意见处理之后又核对了一遍）', 'PR #61 只读审查的 14 条、整改复查的 11 条意见都处理之后）')
s = once(s, '**只读审查（PR #61）之后又补了一轮**：三份判据（安顿脚本、界面三处核对、故障注入）被打断时（Ctrl-C、kill、终端关掉）先关掉自己起的应用、再清 Xvfb，退出码 143——以前只清 Xvfb，应用是 setsid 起的、收不到终端的信号；关应用的那个收尾是界面起来之后才挂上的，起界面之前只清 Xvfb（不会去关别人的应用）；启动器先 cd 到仓库根再起 Xvfb，调用方从别的目录调它也清得掉。30 条测试守着（~scripts/tests/xvfb_reap_test.py~）——第一版只有 10 条、只钉写法，审查者自己做的 6 项变异全部存活；现在收尾函数、清单结尾、计数函数都是抽出来配替身执行的（返修的第一版用标志记「界面起来了」，我自己的变异检查有 2 项存活，才改成现在这样）。',
       '**只读审查（PR #61）和整改复查之后补了两轮**：三份判据（安顿脚本、界面三处核对、故障注入）被打断时（Ctrl-C、kill、终端关掉）先关掉自己起的应用、再清 Xvfb，退出码 143——以前只清 Xvfb，应用是 setsid 起的、收不到终端的信号。收尾从调启动器之前就挂着，只认这个 home 的应用（进程环境里的 ~DS_BOT_HOME~）和自己记下的转发，别人的不碰；启动器还没返回时被打断也算（第二版到「启动器返回之后」才挂，整改复查用实验指出这个窗口）。安顿脚本在启动器什么都没起就退出时不往端口上说 Browser.close。启动器先 cd 到仓库根再起 Xvfb（判定库版自己起 Xvfb 的那一处也是），调用方从别的目录调它也清得掉；~XVFB_PIDFILE~、~GUI_UP_T0~ 给相对路径也对了。@@XVFB_N@@ 条测试守着（~scripts/tests/xvfb_reap_test.py~）——第一版只有 10 条、只钉写法，审查者自己做的 6 项变异全部存活；现在收尾函数、清单结尾、计数函数都是抽出来配替身执行的，启动器还在等的那一段也真的打断过。还留着的：只给脚本自己发信号（不给整个进程组）时，要等启动器自己返回（最多 60 秒）才收尾；另外四份自带清法的脚本（崩溃恢复、插件可见性、启动时序采样、带 key 实走）还没并到库函数上，记进了 PLAN 的待办。')
s = once(s, '、~~/bot~ 等）', '、~~~/bot~ 等）') if False else (rep(s, '、' + BT + BT + '/bot' + BT + ' 等）', '、' + BT + '~/bot' + BT + ' 等）') if stage == 1 else s)
s = once(s, '）。7 条测试守着（~scripts/tests/fault_probe_quiet_test.py', '）。8 条测试守着（~scripts/tests/fault_probe_quiet_test.py')
save(KI, s, s0)

# ---------- 验收表 ----------
s0 = s = load(REPO, ACC)
s = once(s, '295 条全过（第 32 轮，PR #61 只读审查返修之后；其中判定库 ~verdict_library_test.py~ 24 条、~xvfb_reap_test.py~ 30 条、~fault_probe_quiet_test.py~ 7 条、',
       '@@PYTEST_N@@ 条全过（第 32 轮，PR #61 只读审查、整改复查两次返修之后；其中判定库 ~verdict_library_test.py~ 24 条、~xvfb_reap_test.py~ @@XVFB_N@@ 条、~fault_probe_quiet_test.py~ 8 条、')
s = site(s, '算不上 K-059 修好了的证据，证据是那条测试和变异检查）。证据 ~m17-xvfb-reap-2026-12-10~ |',
       '算不上 K-059 修好了的证据，证据是那条测试和变异检查）。只读审查返修之后（~af80569b~）13 步一致，第 12 步没过是和整改复查子代理的实验撞车（它起的替身被演示脚本数成了没退的应用），单独重跑通过。@@RUN_E_SHORT@@证据 ~m17-xvfb-reap-2026-12-10~ |')
s = site(s, '变异检查 39 项（第一版 13 项，只读审查返修之后 26 项）；在本分支上重跑入库的验收清单两遍（第一遍 13 步一致，第二遍 14 步一致）；只读审查的报告在 ~reviews/~',
       '变异检查 @@MUT_N@@ 项（第一版 13 项，只读审查返修之后 26 项，整改复查返修之后 @@MUT3_N@@ 项）；在本分支上重跑入库的验收清单@@RUNCOUNT@@（第一遍 13 步一致，第二遍 14 步一致@@RUN3@@）；只读审查、整改复查的报告在 ~reviews/~')
s = site(s, '0.4.7（repo 25d390b6、442f136b；读数表由脚本从原始记录里抽', '0.4.7（repo 25d390b6、442f136b、af80569b@@E_LIST@@；读数表由脚本从原始记录里抽')
s = once(s, 'PR #61 的只读审查子代理把两遍的读数逐格对过原始记录）', 'PR #61 的只读审查子代理把前两遍的读数逐格对过原始记录）')
save(ACC, s, s0)

# ---------- PLAN ----------
s0 = s = load(REPO, PLAN)
s = once(s, '返修后 30 条：收尾函数、清单结尾、计数函数都是抽出来配替身执行的；另修了「被打断时不关应用」（三份判据；起界面之前只清 Xvfb，起来之后才挂上关应用的收尾）和「启动器在仓库根目录下起 Xvfb」。',
       '返修后 @@XVFB_N@@ 条：收尾函数、清单结尾、计数函数都是抽出来配替身执行的，启动器还在等的那一段也真的打断过；另修了「被打断时不关应用」（三份判据；收尾从调启动器之前就挂着，只认自己起的应用）、「启动器在仓库根目录下起 Xvfb」、启动器漏转的两个相对路径、判定库版自己起 Xvfb 的那一处、探针接线的测试。合并前经只读审查（14 条）、整改复查（11 条）返修两轮。')
if stage == 1:
    k060 = [l for l in s.split(NL) if l.startswith('- [x] K-060（第 32 轮重跑清单时查出')]
    assert len(k060) == 1, len(k060)
    todo = '- [ ] 第 33 轮候选（PR #61 整改复查 N8）：把崩溃恢复、插件可见性、启动时序采样、带 key 实走四份脚本里各自写的清 Xvfb 换成 ~scripts/lib/xvfb.sh~（现在能清，但清不掉时不出声）。'
    s = rep(s, k060[0] + NL, k060[0] + NL + todo.replace('~', BT) + NL)
save(PLAN, s, s0)

# ---------- 更新说明 ----------
s0 = s = load(REPO, RN)
if stage == 1:
    a = s.index('## 2026-12-10 · 判据脚本自己起的 Xvfb 会清掉')
    b = s.index(NL + '## ', a + 5)
    s = s[:a] + unsw(s[a:b], RN) + s[b:]
s = site(s, '变异检查 39 项（第一版 13 项；只读审查返修之后 26 项，含审查者自己做的 6 项——它们在第一版上全部存活）；在本分支上重跑入库的验收清单两遍：',
       '变异检查 @@MUT_N@@ 项（第一版 13 项；只读审查返修之后 26 项，含审查者自己做的 6 项——它们在第一版上全部存活；整改复查返修之后 @@MUT3_N@@ 项）；在本分支上重跑入库的验收清单@@RUNCOUNT@@：')
s = site(s, '测试从 257 条增加到 295 条。两遍清单是主 agent 自己跑的；合并前请了只读审查子代理（见下面「只读审查与返修」和 work/LOG.md 第 32 轮）。',
       '@@RUN_E_RN@@测试从 257 条增加到 @@PYTEST_N@@ 条。清单是主 agent 自己跑的；合并前请了只读审查、整改复查两个子代理（见下面两条和 work/LOG.md 第 32 轮）。')
s = once(s, 'AI 幻觉日志新增 H-107 到 H-120（共 120 条）', 'AI 幻觉日志新增 H-107 到 H-124（共 124 条）')
s = once(s, '、测试台子把「起来之后才挂」的收尾提前挂上了。',
       '、测试台子把「起来之后才挂」的收尾提前挂上了；整改复查之后又记四条：让整改复查和验收清单同时跑（它起的替身被演示脚本数成了没退的应用）、往变异列表里插两项插进了上一项的字符串里、第二版收尾的窗口测试台子看不见、文档补丁里的波浪号占位有 40 处（16 行）没换回反引号。')
bullet = '- **整改复查与返修（合并前）**：另请一个只读子代理逐条核上面 14 条的处理（10:17–10:53）：通过，另提 11 条不阻塞，没有高严重度的。最要紧的是「被打断时先关应用」还留着一个窗口——启动器还没返回时被打断，界面核对、故障注入两份仍不关自己起的应用（它用实验证实）。另有：安顿脚本在启动器什么都没起时也往端口上说 Browser.close；取不到库函数的守卫只有写法检查；判定库版自己起 Xvfb 没在仓库根下；启动器漏转两个相对路径；探针接线没有测试；三处文档计数或笔误。处理了 9 条；1 条（另外四份脚本各自写的清法）记进下一轮的待办；1 条是更新这个 PR 的正文。返修后收尾改成从调启动器之前就挂着、只认这个 home 的应用；测试加到 @@PYTEST_N@@ 条；第三版变异 @@MUT3_N@@ 项全部变红。两份审查的报告和变异输出都在 ~m17-xvfb-reap-2026-12-10/~ 里。'
if stage == 1:
    anchor = '审查报告和变异输出都在 ~m17-xvfb-reap-2026-12-10/~ 里。' + NL
    a = anchor.replace('~', BT)
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, a + fill(bullet, V1).replace('~', BT) + NL)
save(RN, s, s0)

# ---------- 幻觉日志 ----------
s0 = s = load(REPO, HALL)
s = once(s, '第 32 轮十三条；', '第 32 轮十八条；')
s = once(s, '| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 45 |', '| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 46 |')
s = once(s, '| 38 |', '| 41 |')
rows = [
'| H-121 | 第 32 轮 | 工具误用 | 整改复查子代理在跑信号实验（起命令行开头和 DS-Bot 主进程一样的替身应用）的同时，我在同一台机器上跑入库的验收清单；任务书里只写了「会有一个 :96 是清单的，别动它」，没想到它的替身会被清单数成「没退干净的应用」 | 清单第三遍的第 12 步（演示）报「健康检查之后应用没有完全退出：app=432578」——不是产品的毛病；这一遍成了 13 步一致，第 12 步要单独重跑 | 复查者回话认领（它 foot-launch-term 那一遍故意留活的替身，进程号文件里就是 432578）；和 H-108 是同一类 | 清单在跑的时候，机器上不能有别的会起「像 DS-Bot 的进程」的东西——派子代理要么排在清单前面，要么任务书里明确禁掉这类实验；第 12 步单独重跑通过之后才算 | m17 的 README；work/LOG.md 第 32 轮 |',
'| H-122 | 第 32 轮 | 工具误用 | 往变异脚本的列表里插两项（N19、N20）时，按「以 N18 开头的那一行」定位，而 N18 的定义有三行，两项被插进了 N18 的三引号字符串里 | 26 项的那一遍跑到第 18 项中止（锚点对不上），前 23 项的结果有效、最后三项要补跑；多花十分钟 | 跑的时候 AssertionError；读脚本才看见 | 往列表里插项按「上一项的收尾」定位；锚点预检要连列表本身一起查（这次只查了替换用的锚点）；补跑的三项在输出里单独记一段 | m17 的 mutation-r3.txt |',
'| H-123 | 第 32 轮 | 判据写错 | 「被打断时先关应用」的第二版把关应用的收尾放在启动器返回之后才挂；测试台子里的启动器又是立刻返回的，所以每条测试都过。启动器要等团队窗口页、最多 60 秒，这期间应用已经起来了 | 文档写着「被打断时先关掉自己起的应用」，实际有一个窗口会留下应用；我自己的 26 项变异也查不出来（没有一项是冲着这个窗口的） | 整改复查（N1）：它让假启动器起了替身再等 40 秒，第 4 秒打断，应用还活着 | 测试台子要像真的：启动器会等；每条「被打断」的路径都要有「在哪一刻打断」的用例（调启动器之前、启动器还在等、返回之后）；写「都一样」之前把时间线过一遍 | m17 的 README；work/LOG.md 第 32 轮 |',
'| H-124 | 第 32 轮 | 工具误用 | 第一版返修的文档补丁里用波浪号夹着代码占位，有 40 处（分布在 16 行里：更新说明 1 行、证据页 7 行、日志 8 行）忘了换回反引号就写了进去；写完没有回读 | 对外发布的更新说明里提交号和路径显示成波浪号夹着的样子；两份内部文档同样 | 我 grep 波浪号数出来的（整改复查核对 N3 时顺口提了一句） | 补丁写完回读；提交前 grep 一遍波浪号（这次全部换回，见 r3fix-docs3.py） | work/LOG.md 第 32 轮 |',
]
if stage == 1:
    lines = s.split(NL)
    idx = [i for i, l in enumerate(lines) if l.startswith('| H-120 |')]
    assert len(idx) == 1, idx
    lines[idx[0] + 1:idx[0] + 1] = rows
    s = NL.join(lines)
save(HALL, s, s0)

# ---------- 证据页 ----------
s0 = s = load(REPO, M17)
if stage == 1:
    a = s.index('## 只读审查（PR #61，合并前）与返修')
    s = s[:a] + unsw(s[a:], M17)
    s = rep(s, '、' + BT + BT + '/bot' + BT + ' 等', '、' + BT + '~/bot' + BT + ' 等')
s = site(s, '（又修了 K-060，第二遍清单）。两遍都是从干净的检出跑 ~m15-wait-window-2026-12-09/scripts/accept.sh~。',
       '（又修了 K-060，第二遍清单）；~af80569b~（只读审查那 14 条的返修，第三遍清单）。三遍都是从干净的检出跑 ~m15-wait-window-2026-12-09/scripts/accept.sh~。',
       '（又修了 K-060，第二遍清单）；~af80569b~（只读审查那 14 条的返修，第三遍清单）和 ~@@E@@~（整改复查那 11 条的返修，第四遍清单）。四遍都是从干净的检出跑 ~m15-wait-window-2026-12-09/scripts/accept.sh~。')
s = once(s, '实现、测试、变异检查和两遍清单都是主 agent（GLM）自己做的；本页入库时还没有第二家人复核（见 work/LOG.md 第 32 轮和 PR #61 里之后的记录）。',
       '实现、测试、变异检查和@@RUNCOUNT@@清单都是主 agent（GLM）自己做的；合并前请了两个只读子代理（只读审查、整改复查，都走会话默认路由，见最后一节）。')
s = once(s, '| 改成十二条，补上 |', '| 改成十四条（先改成十二条，被整改复查查出差 2，见下面 N3），补上 |')
FILES_OLD = '- ~mutation.txt~、~mutation-quiet.txt~、~mutate.py~、~mutate2.py~：两份变异检查的输出和脚本（都是在最后的代码上跑的，见上面「变异检查」）。'
def files_text(V):
    bullets = [
        '- ~reviews/review-1.md~、~reviews/recheck-1.md~：合并前两个只读子代理的报告原文（没有改动）。只读审查那一份里提到了主检出当时还没提交的文件名和一个未跟踪的目录名，不是凭证。',
        '- ~mutation-r3.txt~、~mutation-r3a-first.txt~、~mutate3.py~、~anchor-check.py~、~pytest-r3.txt~：只读审查返修之后的变异检查（26 项；第一版那一遍 24 项里 2 项存活）和全量 pytest。',
        '- ~mutation-r3b.txt~、~mutate4.py~、~mutants-r3.json~、~anchor-check4.py~、~pytest-r3b.txt~：整改复查返修之后的变异检查（@@MUT3_N@@ 项）和全量 pytest。',
        '- ~run-af80569b/~、~rerun-12/~、~rerun12.sh~：第三遍清单和第 12 步的单独重跑。',
        '@@RUN_E_FILES_BULLET@@',
    ]
    return FILES_OLD.replace('~', BT) + NL + NL.join(x.replace('~', BT) for x in map(lambda b: fill(b, V), bullets) if x)
a, b = files_text(V1), (files_text(V2) if stage == 2 else None)
if stage == 1:
    s = rep(s, FILES_OLD.replace('~', BT), a)
else:
    s = rep(s, a, b)
anchor = '全量 pytest 295 条（~pytest-r3.txt~）。'.replace('~', BT)
sec1 = fill(SEC_M17, V1).replace('~', BT)
if stage == 1:
    s = rep(s, anchor, anchor + NL + NL + sec1)
else:
    s = rep(s, sec1, fill(SEC_M17, V2).replace('~', BT))
save(M17, s, s0)

# ---------- 日志 ----------
s0 = s = load(REPO, LOG)
if stage == 1:
    a = s.index('### 只读审查（合并前，07:49–08:40）与返修')
    s = s[:a] + unsw(s[a:], LOG)
s = once(s, '幻觉日志「四条」改成十二条', '幻觉日志「四条」改成十四条（先改成十二条，被整改复查查出差 2）')
s = once(s, '标志是在测试没走到的地方置的，我自己的变异检查 24 项里 N13、N17 存活，才改成两段。',
       '标志是在测试没走到的地方置的，我自己的变异检查 24 项里 N13、N17 存活，才改成两段。（整改复查指出「两段」留着一个窗口，见下一小节。）')
sec1 = fill(SEC_LOG, V1).replace('~', BT)
if stage == 1:
    s = s.rstrip(NL) + NL + NL + sec1 + NL
else:
    s = rep(s, sec1, fill(SEC_LOG, V2).replace('~', BT))
save(LOG, s, s0)

print('第 %d 段%s：%d 个文件有改动' % (stage, '，已写' if write else '（试跑）', len(done)))
