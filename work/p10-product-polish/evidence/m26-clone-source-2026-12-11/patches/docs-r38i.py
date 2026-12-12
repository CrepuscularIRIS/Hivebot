#!/usr/bin/env python3
"""第二次复核（review-r38b，在 6e5d3d69 上：通过、必改 0、不阻塞 8）之后的文档补丁——证据页 README 以外的六份。
用法：python3 docs-r38i.py <检出> [--write]（在 docs-r38h.py 之前或之后都行）。读 /tmp/r38-run/m26e-facts.json。"""
import io, json, re, sys
from pathlib import Path
BT = chr(96)
T = lambda s: BT + s + BT
R = Path(sys.argv[1]).resolve(); WRITE = "--write" in sys.argv
F = json.load(io.open("/tmp/r38-run/m26e-facts.json", encoding="utf-8"))
H8, t = F["head"], F["t"]
m2b = {r[1]: r[0] for r in F["m2b_rows"]}
M19 = ("M19 也变红" if m2b.get("M19") == "KILLED" else "M19 存活——它的改法是把一句不带原因的分支插在 *) 之前，被 27e718e3 先加的那一句挡在后面，不是测试没守住；同一个意思作者的 E02 变红")
FILES = {}


def edit(path):
    if path not in FILES:
        FILES[path] = [(R / path).read_text(encoding="utf-8"), (R / path).read_text(encoding="utf-8")]
    return FILES[path]


def sub(path, old, new):
    o = edit(path)
    assert o[1].count(old) == 1, (path, o[1].count(old), old[:60])
    o[1] = o[1].replace(old, new)


def after_line(path, prefix, new):
    o = edit(path)
    L = o[1].split("\n")
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hit) == 1, (path, prefix, hit)
    L[hit[0] + 1:hit[0] + 1] = new.split("\n")
    o[1] = "\n".join(L)


def append_line(path, prefix, text, first=False):
    o = edit(path)
    L = o[1].split("\n")
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert hit and (len(hit) == 1 or first), (path, prefix, hit)      # first=True：更新说明里同名的小节有好几个，只改最上面那一节（这一轮的）
    hit = hit[:1]
    l = L[hit[0]].rstrip()
    L[hit[0]] = (l[:-2].rstrip() + text + " |") if l.endswith(" |") else (l + text)
    o[1] = "\n".join(L)


def append_end(path, text):
    o = edit(path)
    assert o[1].endswith("\n"), path
    o[1] = o[1] + "\n" + text.strip() + "\n"


LOG = "work/LOG.md"
sub(LOG, "复核者的 33 项变异在 " + T("b9abbf4e") + " 上原样重跑，31 项都变红（它在 " + T("19465ef4") + " 上是变红 27、存活 6）",
    "复核者的 33 项变异：它在 " + T("19465ef4") + " 上是变红 27、存活 6；补测试之后在 " + T("c246752e") + " 上原样重跑是变红 31、存活 0、跳过 2（Y24、Y33 的锚点被 " + T("b9abbf4e") + " 改掉了那一行；照原意重做，2 项都变红）")
sub(LOG, "（第 3 遍是 done：那一遍没用 ask_user，W1 被切断后在下一次启动时续跑完）；下一次启动因为有没回答的提问不续跑。",
    "（第 3 遍是 done：那一遍没用 ask_user，W1 被切断后在 02b 安顿里点了 1 次 Continue 之后了结，13:21:22）；第 4 遍的安顿也点过 1 次 Continue，W1 还是没有做完——带着没回答的提问时不续跑（推断：那次 Continue 是不是点在 W1 上，入库材料里看不出来；第二次复核之后补正）。")
append_end(LOG, """**第二次复核（16:40–16:58，review-r38b，在 %s 上）。** 通过；必改 0 条、不阻塞 8 条。它实跑的基线 152 passed、model_check 15/0；它自己的 33 项原样重跑是变红 31、存活 0、跳过 2，逐行和入库记录相同；K-081 的诊断成立（引的 DS-Bot 源码几行和 0.4.7 一致）。它又对 K-081 那三处改动做了 21 项变异：变红 14、存活 5（活的都是时间常数和说明文字）。8 条：(1) 上一段里 33 项的那一句写错了（已改）；(2) README 里假令牌的处数是收它的笔记之前算的；(3) K-081 的诊断漏了两条入库证据（两遍的 02b 安顿都点过 1 次 Continue），有一句是推断；(4) KNOWN-ISSUES 里 K-081 的出处路径重复了一段；(5) 幻觉日志三条新行的顺序；(6) K-081 那三处改动没有入库的变异记录；(7) README「第四遍的作者」「第五遍的作者」读起来像两个人；(8) %s 的 sqlite3.connect 在 try 外面。全文和它的输出入库在 m26 的 reviews/（recheck-2.md、recheck-2-out/）。

**处置（17:00–17:04，提交 %s、%s）。** 先红后绿：补的 5 条测试对着复核时的提交是 %s，改完两个文件 %s。改的：%s 的 work_status 把连接也放进 try（连接出错是 4 并说原因）；%s 的 A4.1 读不到（退出码 4）时单独一行「读不到……」并带原因；测试多 5 条（读不到时那一行说什么、连接出错是 4 并说原因、最多 40 次 × 3 秒、每 3 秒和默认 60 秒、最后一次页面求值出错时不清掉上一次的返回），pytest 行 442 → 447。文档那 6 条是手改的补丁（证据页 README、这一篇、已知缺陷、幻觉日志）。

**第六遍（作者；%s，%s 的干净检出 /tmp/bot-wt/r38q；20 单元不重跑，它的脚本没动）。** %s 起跑：以前各批变异原样重跑——四批 87 项变红 70、存活 0、跳过 17；开场判据 4 项都变红；复核第一轮的 9 处都变红；它的 33 项变红 31、跳过 2，重做 2 项都变红；它第二轮的 18 项变红 15、存活 1（M15：我补的那条断言钉不住，见下）、跳过 2（M08、M17 的锚点在它的脚本里不唯一，由它补做的 3 项覆盖）；补做的 3 项里 M08、M17 都红，M19 存活（它的改法把一句不带原因的分支插在 *) 之前，被新加的带原因的那一句挡在后面，轮不到执行；同一个意思由作者的 E02 覆盖）；作者的 E 批脚本第一次自己报错（E01 改出来是缩进错，pytest 报的是 error，脚本取汇总行时取空了），脚本改过之后才有记录；全量 %s；清单 %s–%s：和期望一致的步骤 %d、不一致的步骤 %d，核对两行都是 %s。

**钉住轮询间隔的断言（17:36，提交 %s）和第六遍的第二段（%s，%s 的干净检出 /tmp/bot-wt/r38q2）。** 先红后绿：对着复核者的 M15（3000 改成 30000），改之前 %s（钉不住），改之后 1 failed；不带变异 %s。只改一行测试，脚本没动，收集到的条数不变。在它的干净检出上重跑用到 %s 的三批变异和全量：18 项变红 %d、存活 %d、跳过 2；补做的 3 项里 M08、M17 都红、M19 存活（同上）；作者的 E01–E06 都变红（%s）；全量 %s；model_check %s。清单没有再跑：脚本和 %s 相同。

**作者出的错（第二次复核之后）。** H-203：提交 %s 带着一条红的全量推上去了（文档守卫的输出接了管道，退出码被盖住，后面的提交和推送照常往下走）；一分钟后发现，%s 改掉，之后提交之前先看守卫的退出码。H-204：提交 %s 的说明里写「时间常数钉住了」，其中钉轮询间隔的那条断言比的是子串「3000」，「30000」里也带着它，钉不住；第六遍里复核者的 M15 照样存活才发现，%s 改掉。""" % (
    T("6e5d3d69"), T("fresh_boot_evidence.py"), T("27e718e3"), T(H8), T("2 failed, 81 passed in 0.49s"), T("83 passed in 0.45s"), T("scripts/fresh_boot_evidence.py"), T("scripts/fresh-boot.sh"),
    T("/tmp/r38-run/rerun-6.sh"), T(H8), t["m87"], T(F["pytest_d5"]), t["acc"], t["acc"], F["acc_same"], F["acc_diff"], T(H8),
    T(F["head2"]), T("/tmp/r38-run/rerun-6b.sh"), T(F["head2"]), T("6 passed"), T("6 passed"), T("crash_probe_test.py"), F["m2"][1], F["m2"][2], T(F["e_base"]), T(F["pytest"]), F["mc"], T(H8),
    T("27e718e3"), T(H8), T("27e718e3"), T(F["head2"])))
KI = "docs/product/KNOWN-ISSUES.md"
sub(KI, "m26-clone-source-2026-12-11/k081-diag//k081-diag/", "m26-clone-source-2026-12-11/k081-diag/")
sub(KI, "下一次启动也不续跑（有没回答的提问就不自动续跑）", "下一次启动也不续跑（带着没回答的提问时，安顿里点 Continue 也不续跑——这是推断，见证据页 k081-diag/02b-settle-continue.txt）")
HL = "docs/product/AI-HALLUCINATION-LOG.md"
o = edit(HL)
L = o[1].split("\n")
i202 = [i for i, l in enumerate(L) if l.startswith("| H-202 |")]
i201 = [i for i, l in enumerate(L) if l.startswith("| H-201 |")]
assert len(i202) == len(i201) == 1 and i202[0] == i201[0] - 1, (i202, i201)
L[i202[0]], L[i201[0]] = L[i201[0]], L[i202[0]]
o[1] = "\n".join(L)
after_line(HL, "| H-202 |", "| H-203 | 第 38 轮第二次复核之后 | 工具误用 | 提交 %s 是带着一条红的全量推上去的：改完 ACCEPTANCE 的 pytest 行之后跑三个文档守卫，输出接了管道（取最后一行），退出码被管道盖住，后面的提交和推送照常往下走 | 实际：文档守卫 1 failed——pytest 行里「新的 crash_probe_test.py 4 条」是 K-081 时的说法，和同一行现在的「6 条」矛盾 | 一分钟后跑守卫看明细时发现 | 下一个提交 %s 改了说法（32 passed）；之后提交前的守卫先写文件、再看退出码，不是 0 就不提交 | work/LOG.md 第 38 轮「作者出的错」；m26 的 tdd/guard-after-q2.txt |" % (T("27e718e3"), T(H8)))
after_line(HL, "| H-203 |", "| H-204 | 第 38 轮第二次复核之后 | 判据写错 | 提交 %s 的说明里写「K-081 那三处的时间常数钉住」：钉轮询间隔的那条断言是 assertIn(\"const NEWPART_POLL_MS = 3000\", text)——「3000」是「30000」的子串，钉不住 | 实际：复核者的 M15（3000 改成 30000）在 %s 的干净检出上原样重跑时照样存活（18 项里活 1 项） | 第六遍的变异记录里看到 M15 存活；手工把这个变异打上去跑一遍确认 | 提交 %s 把断言改成连着换行符一起比；先红后绿的输出在 m26 的 tdd/red-13、green-13 | work/LOG.md 第 38 轮「作者出的错」；m26 的 mutations/on-%s-mut2-before-the-pin.txt |" % (T("27e718e3"), T(H8), T(F["head2"]), H8))
sub(HL, "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 70 |", "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 71 |")
sub(HL, "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 71 |", "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 72 |")
sub(HL, "只读复核之后三条；", "只读复核之后三条，第二次复核之后两条；")
AC = "docs/product/ACCEPTANCE.md"
append_line(AC, "| 入库的验收清单 " + T("m15-wait-window-2026-12-09/scripts/accept.sh"),
            "；第二次复核之后在 %s 上第六遍：和期望一致的步骤 %d、不一致的步骤 %d（不过的是第 7 步：界面核对第 3 项打开 Team 页的那一下点错了一行，K-082，判据脚本自己的毛病），清单自己核对的两行都是 %s；证据 %s；修了之后在最终提交 %s 上第七遍：14 步一致、0 步不一致，第 7 步 R3 OK，克隆核对的两行都是 %s；证据 %s；第三次复核之后在最终提交 %s 上第八遍：第 2 步不过（A4-worker 偶发，K-019；02b 到 07 没跑，证据 %s），同一个提交上第九遍：14 步一致、0 步不一致，第 7 步 R3 OK，克隆核对的两行都是 %s；证据 %s" % (T(H8), F["acc_same"], F["acc_diff"], T(H8), T("m26-clone-source-2026-12-11/rerun-accept-6/"), T("a92f74d1"), T("a92f74d1"), T("m26-clone-source-2026-12-11/rerun-accept-7/"), T("a592d613"), T("m26-clone-source-2026-12-11/rerun-accept-8/"), T("a592d613"), T("m26-clone-source-2026-12-11/rerun-accept-9/")))
RN = "docs-public/RELEASE-NOTES.md"
RN_APPEND = lambda prefix, text: append_line(RN, prefix, text, first=True)
after_line(RN, "  - 只读复核之后重跑清单，第 5 步不过，查出是第 2 步的判据在标记文件出现后就停引擎",
           "  - 第二次复核之后又改：验收判据读不到 worker 接的第一件委派的状态时，那一行说「读不到」并带原因；连接出错也算读不到。测试多 5 条。产品代码没动。")
RN_APPEND("- **数**：", " 第二次复核之后测试 450 条（最后 3 条是 K-082 的）；在 %s 和 %s 的干净检出上以前各批变异原样重跑：四批 87 项变红 70，复核者两轮的 33 + 21 项和作者补的 6 项里，除了 2 项锚点过期（已重做、都变红）和 1 项被新加的分支挡住（同一个意思由作者的一项覆盖、变红）之外都变红；全量 447 条全过。" % (T(H8), T(F["head2"])))
RN_APPEND("- **重跑**",            " 第二次复核之后在 %s 上第六遍：入库的验收清单和期望一致的步骤 14、不一致的步骤 0；之后只改了一行测试的 %s 上重跑了用到它的三批变异和全量。" % (T(H8), T(F["head2"])))
sub(RN, "只读复核之后又新增三条（H-200 到 H-202，共 202 条）", "只读复核之后又新增三条（H-200 到 H-202），第二次复核之后又新增两条（H-203：一个提交带着红着的文档守卫推上去了；H-204：一条钉不住的断言被说成钉住了），共 204 条")
RN_APPEND("- **只读审查（合并前）**", " 它又看了处置、K-081 和最后一批文档（在 %s 上）：通过，必改 0 条、不阻塞 8 条（6 条是文档，手改；2 条是判据脚本的出错说明，提交 %s）。" % (T("6e5d3d69"), T("27e718e3")))
RN_APPEND("- **没做的**", " 第四遍安顿里那一次 Continue 点在哪条委派上，入库材料里看不出来（推断）")
PL = "work/p10-product-polish/PLAN.md"
o = edit(PL)
L = o[1].split("\n")
hit = [i for i, l in enumerate(L) if l.startswith("- [x] K-081（")]
assert len(hit) == 1, hit
L[hit[0]] = L[hit[0]].rstrip() + " 第二次复核之后又改了出错时的两处说明并补 5 条测试（%s，pytest 行 447），第六遍清单 14 步一致（m26 的 rerun-accept-6/）。「带着没回答的提问时不续跑」这一句是推断（复核第 3 条补正）。" % T("27e718e3")
o[1] = "\n".join(L)
# ---- 第七遍和 K-082（第六遍清单第 7 步不过）
H8C = T("a92f74d1"); R7 = F["r7"]
append_end(LOG, """**第六遍清单第 7 步不过（K-082，当场修）。** 第六遍的清单：和期望一致的步骤 %d、不一致的步骤 %d，不过的是第 7 步（界面三处核对）——R3 FAIL「设置窗里没有打开 Team 页」。在同一个试验 home 上把这一步单独重跑 3 遍，都是同一个结果。原因在判据脚本自己：%s 的 goto_team 用探针的「按文字点」：它先比整段文字，比不上再退到「包含」；设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行先被「包含」命中，点过去开的是聊天页。成员叫 TEAM_TOOLS、Worker、Ops 的那几遍命中的才是左栏那一项，所以以前没露出来。先红后绿：新测试 scripts/tests/ui_footprint_goto_team_test.py 3 条，对着改之前的函数 3 failed，改之后 3 passed；文档守卫和它一起 35 passed。提交 %s（18:04:46）。改之后在同一个 home 上单独重跑这一步 3 遍都过。产品代码没动。

**第七遍（作者；最终提交 %s 的干净检出 /tmp/bot-wt/r38q2；20 单元不重跑）。** %s 起跑；全量 %s；model_check %s；清单 %s–%s：和期望一致的步骤 %d、不一致的步骤 %d，accept 自己的 rc=%d；第 7 步 R3 OK；第 11、12 步克隆核对的两行都是 %s；%s。变异记录沿用第六遍的两段（那些脚本和测试没有变）。

**又出的错。** H-205：界面核对第 3 项的判据从写下起就靠「包含」碰运气点到左栏那一项，脚本里的注释一直写着「探针按文字精确匹配点左栏那一项」；这次才对着真的界面查出来。""" % (
    F["acc_same"], F["acc_diff"], T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"), H8C, H8C, R7["t0"], R7["pytest"], R7["mc"], R7["t_full"], R7["t_acc"],
    R7["acc_same"], R7["acc_diff"], R7["accept_rc"], H8C, R7["end"].split(" 负载")[0]))
RN_APPEND("- **重跑**", " 最终提交 %s 的干净检出上第七遍：全量 %s；入库的验收清单 14 步一致、0 步不一致（第 7 步 R3 OK）。清单没有在 %s（只改了一行测试）上再跑" % (H8C, R7["pytest"], T(F["head2"])))
sub(RN, "第二次复核之后又新增两条（H-203：一个提交带着红着的文档守卫推上去了；H-204：一条钉不住的断言被说成钉住了），共 204 条",
    "第二次复核之后又新增三条（H-203：一个提交带着红着的文档守卫推上去了；H-204：一条钉不住的断言被说成钉住了；H-205：界面核对第 3 项的判据靠「包含」碰运气点左栏那一项，脚本里的注释一直写着「精确匹配」），共 205 条")
sub(RN, "全量 447 条全过。", "全量 447 条全过；K-082 之后 450 条。")
o = edit(PL)
L = o[1].split("\n")
hit = [i for i, l in enumerate(L) if l.startswith("- [x] K-081（")]
assert len(hit) == 1, hit
L[hit[0]] = L[hit[0]].replace("第六遍清单 14 步一致（m26 的 rerun-accept-6/）", "第六遍清单 13 步一致、第 7 步不过（K-082），修了之后第七遍在最终提交 a92f74d1 上 14 步一致（m26 的 rerun-accept-6/、rerun-accept-7/）")
assert "K-082" in L[hit[0]]
L[hit[0] + 1:hit[0] + 1] = ["- [x] K-082（第 38 轮第六遍清单第 7 步不过时记、当场修，PR #70，" + T("a92f74d1") + "）：验收清单第 7 步（界面三处核对）打开设置窗 Team 页的那一下用探针的「按文字点」，比不上整段文字时退到「包含」；成员 Bot 的名字里带着「Team」（那一遍 Chief 起的是 TeamTools）时点到的是侧栏里它的会话行，第 3 项误报不过。前面几遍成员叫 TEAM_TOOLS、Worker、Ops，没露出来。改成按「第一行正好是 Team」找左栏那一项的坐标再点，没切过去就再点（最多三次）；新测试 scripts/tests/ui_footprint_goto_team_test.py 3 条，先红后绿；同一个 home 上重跑 3 遍都过；最终提交上第七遍 14 步一致。"]
hit = [i for i, l in enumerate(L) if l.startswith("| 已知缺陷清单 |")]
assert len(hit) == 1
L[hit[0]] = L[hit[0]].replace("第 38 轮 80 条（最大编号是 K-081）", "第 38 轮 81 条（最大编号是 K-082）").rstrip() + " 第六遍清单第 7 步不过之后又新增 K-082（判据脚本自己的毛病，当天修了）。"
assert "K-082" in L[hit[0]]
o[1] = "\n".join(L)
sub(KI, "第四遍清单第 5 步不过之后新增 K-081），基座", "第四遍清单第 5 步不过之后新增 K-081；第六遍清单第 7 步不过之后又新增 K-082、当天修掉），基座")
after_line(KI, "| K-080 |", "| K-082 | 验收清单第 7 步（界面三处核对，" + T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh") + " 的 goto_team）用探针的「按文字点」打开设置窗的 Team 页：比不上整段文字时退到「包含」，成员 Bot 的名字里带着「Team」（实测 TeamTools）时点到的是侧栏里它的会话行，第 3 项误报不过 | PR #70（" + T("a92f74d1") + "）：改成按「第一行正好是 Team」找左栏那一项的坐标再点，没切过去就再点（最多三次）；新测试 3 条，先红后绿；同一个 home 上重跑 3 遍都过 |")
after_line(HL, "| H-204 |", "| H-205 | 第 38 轮第六遍 | 判据写错 | 界面核对第 3 项的判据（goto_team）用探针的「按文字点」打开设置窗的 Team 页，脚本里的注释写着「探针按文字精确匹配点左栏那一项」，前几遍都记成没问题 | 实际：探针比不上整段文字就退到「包含」；成员 Bot 叫 TeamTools 的那一遍点到的是侧栏里它的会话行，第 3 项误报不过（第六遍清单第 7 步） | 第六遍清单第 7 步不过，单独重跑 3 遍都不过，对着真的界面查（r3-debug.sh） | 按坐标点、没切过去再点；新测试 3 条；KNOWN-ISSUES K-082、证据页「第七遍」 | work/LOG.md 第 38 轮「又出的错」；m26 的 k082-diag/、step07-rerun/、patches/fix-k082.py |")
sub(HL, "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 72 |", "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 73 |")
sub(HL, "第二次复核之后两条；", "第二次复核之后三条；")
# ---- 第三次复核之后（提交 T、第八遍）
H8D = T("a592d613"); R8, R9, T3 = F["r8"], F["r9"], F["t3"]
assert "Xvfb=1 应用=6 引擎=1" in F["end2"]
append_end(LOG, """**第三次复核（18:39–18:46，review-r38b，在 e7ef6275 上）。** 通过；必改 0 条、不阻塞 7 条。它实跑的基线：九个测试文件 160 passed、model_check 15/0；它第二轮的 18 项和补做的 3 项在 e7ef6275 上原样重跑，和入库记录逐行相同；它又写了 19 项针对新改动，活 4 项（G07、G09、G10 是 goto_team 的；一项跳过）。7 条：(1) 证据页把第二次复核记在 d5ed77e4 上（实际在 6e5d3d69），「18 项那一批 16 项都变红」是 e95721d1 上的数；(2) 第六遍、第七遍两张步骤表是坏的；(3) 第二段的结束时刻取错了字段，收尾数到的 Xvfb=1、应用=6、引擎=1 没说明是谁的（是第六遍的清单，那一段和它同时在跑）；(4) 证据页「## 截图」的标题丢了；(5) 更新说明最上面一节多了标点；(6) goto_team 的三条测试没钉住成功条件、点的坐标和等的次数，成员 Bot 要是正好叫「Team」还是会被先点到；(7) step07-rerun/after-fix-*.txt 抬头的提交号是改动之前的。

**处置（提交 %s，18:53:30）。** 第 6 条先红后绿：新测试对着改之前的函数 %s，改之后三个文件 %s。改的：%s 的 goto_team 找左栏那一项时取页面顺序里最后一个同名的钮；%s 3 → 8 条（成功的条件、点的坐标、每轮 10 次、最多 3 轮都钉住；页面切得慢也算这一轮成功）。文档守卫和它一起 %s。复核者的 15 项在改之后的代码上重跑：变红 %d、存活 0、跳过 %d（G01、G02、G05 是写法变了锚点对不上，照原意重做 %s；W04 在它自己的记录里也是跳过）；它的补做 4 项：%s。第 1–5、7 条是文档，在这个提交里改。产品代码没动。

**第八遍（作者；最终提交 %s 的干净检出 /tmp/bot-wt/r38q2；20 单元不重跑）：清单第 2 步不过。** %s 起跑；全量 %s；model_check %s；清单 %s–%s：和期望一致的步骤 %d、不一致的步骤 %d（02-fresh-boot），accept 自己的 rc=%d；02b 到 07 没有跑。不过的是 A4-worker：「marker not written in 180s」——逐会话诊断：Chief 的会话里只有 list_bots 等几个查询，没有派出委派的调用，协调库里没有 W1（no-such-work）。这一次模型在 180 秒里没把第一件活派出去；提交 T 只动了第 7 步的脚本和它的测试，没碰第 2 步的。K-019 那一类偶发（本轮 9 遍里 1 次），已知缺陷 K-019 那一行补了这一次。

**第九遍（作者；同一个提交 %s，干净检出 /tmp/bot-wt/r38q2，整套重来；20 单元不重跑）。** %s 起跑；全量 %s；model_check %s；清单 %s–%s：和期望一致的步骤 %d、不一致的步骤 %d，accept 自己的 rc=%d；第 7 步 R3 OK；第 11、12 步克隆核对的两行都是 %s；%s。PR 头 e7ef6275 的干净检出上也有一遍全量（%s）。

**又出的错（第三次复核指出）。** H-206：提交 e7ef6275 的证据页和更新说明带着五处错推上去了——文档生成脚本改完之后只编译、没在真数据上跑一遍就提交；步骤表的取数格式变了没跟着改。这个提交里重放之后逐段对着真数据看过。""" % (
    H8D, T3["red15"], T3["green15"], T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"), T("ui_footprint_goto_team_test.py"), T3["guard_t"],
    T3["m3_on_t"][1], T3["m3_on_t"][3], ("3 项都变红" if T3["m3_redo"] == [3, 3, 0, 0] else str(T3["m3_redo"])),
    ("4 项都变红" if T3["m3b_on_t"][1] == 4 and T3["m3b_on_t"][2] == 0 else str(T3["m3b_on_t"])),
    H8D, R8["t0"], R8["pytest"], R8["mc"], R8["t_full"], R8["t_acc"], R8["acc_same"][0], R8["acc_diff"][0], R8["accept_rc"],
    H8D, R9["t0"], R9["pytest"], R9["mc"], R9["t_full"], R9["t_acc"], R9["acc_same"][0], R9["acc_diff"][0], R9["accept_rc"], H8D, R9["end"].split(" 负载")[0], T3["pytest_head"]))
sub(KI, "没切过去就再点（最多三次）；新测试 3 条，先红后绿；同一个 home 上重跑 3 遍都过 |",
    "没切过去就再点（最多三次）；新测试 8 条，先红后绿；同一个 home 上重跑 3 遍都过。第三次复核之后（" + H8D + "）：同名的钮取页面顺序里最后一个——成员 Bot 要是正好叫「Team」，先被找到的会是侧栏里它的会话行 |")
after_line(RN, "  - 第二次复核之后又改：验收判据读不到 worker 接的第一件委派的状态时",
           "  - 第六遍清单第 7 步不过之后又改：界面核对的第 3 项打开设置窗 Team 页的那一下改成按左栏那一项的坐标点、点错会再点（K-082；成员 Bot 的名字里带着「Team」时以前会点到它的会话行）。测试多 3 条。产品代码没动。\n"
           "  - 第三次复核之后又改：同名的钮取页面顺序里最后一个；goto_team 的测试钉住成功的条件、点的坐标和等的次数，多 5 条。产品代码没动。")
RN_APPEND("- **重跑**", " 最终提交 %s 的干净检出上：第八遍的清单第 2 步不过（A4-worker 偶发：Chief 在 180 秒里没把第一件活派出去，K-019 那一类），同一个提交上第九遍整套重来——全量 %s；入库的验收清单 14 步一致、0 步不一致（第 7 步 R3 OK）。清单没有在 %s（只改了一行测试）上再跑" % (H8D, R9["pytest"], T(F["head2"])))
sub(RN, "全量 447 条全过；K-082 之后 450 条。", "全量 447 条全过；K-082 之后 450 条，goto_team 的测试加钉之后 455 条。")
sub(RN, "H-205：界面核对第 3 项的判据靠「包含」碰运气点左栏那一项，脚本里的注释一直写着「精确匹配」），共 205 条",
    "H-205：界面核对第 3 项的判据靠「包含」碰运气点左栏那一项，脚本里的注释一直写着「精确匹配」），第三次复核之后又新增一条（H-206：证据页和更新说明带着五处错推上去了——文档生成脚本改完没在真数据上跑一遍），共 206 条")
RN_APPEND("- **只读审查（合并前）**", " 它第三次又看了（在 e7ef6275 上）：通过，必改 0 条、不阻塞 7 条（5 条是文档、1 条是那三行测试的说明文字、1 条是 goto_team 的测试没钉住——提交 " + H8D + "）。")
o = edit(PL)
L = o[1].split("\n")
hit = [i for i, l in enumerate(L) if l.startswith("- [x] K-082（")]
assert len(hit) == 1, hit
L[hit[0]] = L[hit[0]].rstrip() + " 第三次复核第 6 条（" + H8D + "）：同名的钮取页面顺序里最后一个，测试 3 → 8 条（钉住成功的条件、点的坐标、等的次数）；最终提交上第八遍 14 步一致。"
o[1] = "\n".join(L)
after_line(HL, "| H-205 |", "| H-206 | 第 38 轮第三次复核之后 | 工具误用 | 提交 e7ef6275 的证据页和更新说明带着五处错推上去了：第二次复核记在错的提交上、第六遍和第七遍两张步骤表是坏的、第二段的结束时刻取错了字段、「## 截图」的标题丢了、更新说明多了标点 | 实际：文档生成脚本改完之后只编译、没在真数据上跑一遍就提交；步骤表是取数的格式变了（每行从 4 格变成 5 格）没跟着改 | 第三次复核第 1 到 5 条 | 取数和锚点改对，重放之后逐段对着真数据看过 | work/LOG.md 第 38 轮「又出的错」；m26 的 README |")
sub(HL, "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 71 |", "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 72 |")
sub(HL, "第二次复核之后三条；", "第二次复核之后三条，第三次复核之后一条；")
o = edit(KI)
L = o[1].split(chr(10))
hit = [i for i, l in enumerate(L) if l.startswith("| K-019 |")]
assert len(hit) == 1, hit
L[hit[0]] = L[hit[0]].rstrip().rstrip("|").rstrip() + "。第 38 轮第八遍（2026-12-11 19:01–19:05，提交 " + H8D + "）又出现一次、是另一种：180 秒里标记根本没写——逐会话诊断 Chief 的会话里只有 list_bots、list_capabilities 这类查询，没有派出委派的调用（协调库里没有 W1）；同一个提交重跑一遍（第九遍）就过了，本轮 9 遍里 1 次；现场在 m26 的 rerun-accept-8/out/02-fresh-boot.txt |"
o[1] = chr(10).join(L)
for path, (a, b) in FILES.items():
    assert not re.search(r"@@[A-Z_0-9]+@@", b), [l for l in b.split("\n") if re.search(r"@@[A-Z_0-9]+@@", l)][:3]      # work/LOG.md 的旧条目里本来就引过 @@{ 这种写法
    print("将写 %s %+d 行" % (path, b.count("\n") - a.count("\n")))
    if WRITE:
        (R / path).write_text(b, encoding="utf-8")
