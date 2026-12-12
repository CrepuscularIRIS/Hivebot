#!/usr/bin/env python3
"""第二次复核（review-r38b，在 6e5d3d69 上：通过、必改 0、不阻塞 8）之后的文档补丁——证据页 README 这一份。
在提交 Q2（d5ed77e4）的分支工作树上、第六批入库之后跑：用法：python3 docs-r38h.py <检出> [--write]
读 /tmp/r38-run/m26e-facts.json（第六遍的数）。每个旧文本必须恰好出现一次；写完断言不留占位、文件数和清单对得上。"""
import io, json, os, sys
from pathlib import Path
BT = chr(96)
T = lambda s: BT + s + BT
RECHECK2 = """**第二次复核（同一位审查者，在 %(r2)s 上，16:40–16:58；结论在 reviews/recheck-2.md）：通过；必改 0 条，不阻塞 8 条。** 它实跑的基线：八个测试文件 152 passed、model_check 15/0。它核过没问题的：上一轮 10 条的处置（8 条到位、2 条是说明）；它自己的 33 项在 %(r2)s 上原样重跑是变红 31、存活 0、跳过 2，逐行和作者的记录相同；作者的 87 项、开场判据 4 项和 K01–K09 在它的检出上都红；A4.1 不藏该红的（它在第一次停引擎之前，这一步的结论在它之前就判完了）；探针 newpart-idle 以前其实每 1 秒试一次（头注释写错了）、现在才是 3 秒，60 秒的超时和成功时的输出没变，读它的脚本不会读错；K-081 的诊断成立（引的 DS-Bot 源码几行和 0.4.7 一致）；各文档的数对得上；三个提交新增 4692 行扫描没有密钥。它没核的：全量、20 单元、清单整遍、wait_window_test.py（只看了入库的输出）；第 3、4 遍的试验目录不许碰；新收的 48 张截图只看了 2 张。

它自己又对 K-081 那三处改动做了 21 项变异（reviews/recheck-2-mut2.py、recheck-2-mut2b.py；它在 %(r2)s 上的输出在 reviews/recheck-2-out/）：变红 14、存活 5——活的都是时间常数和说明文字（去掉 sleep 3、轮询间隔、默认超时、求值出错时清掉上一次的返回没有用例、读不到时那一行不说原因）。

不阻塞的 8 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | work/LOG.md 写「33 项变异在 b9abbf4e 上重跑，31 项都变红」：入库的记录是 c246752e，而且是变红 31、跳过 2 | work/LOG.md 改对了 |
| 2 | 本页假令牌「一共 8 处」不对：是在收它的笔记之前算的 | 改成定稿时现算的（「先红后绿」那张表下面） |
| 3 | K-081 的诊断漏了两条入库证据（两遍的 02b 安顿都点过 1 次 Continue；第 3 遍的 W1 是在安顿里了结的，不是「在下一次启动时续跑完」）；「有没回答的提问就不续跑」是推断 | 「第四遍第 5 步不过的原因」、work/LOG.md、已知缺陷 K-081 那一行都改了；补 k081-diag/02b-settle-continue.txt（引文和读法） |
| 4 | KNOWN-ISSUES 里 K-081 的出处路径重复了一段 | 改了 |
| 5 | 幻觉日志三条新行的顺序是 H-200、H-202、H-201 | 调成 H-200、H-201、H-202 |
| 6 | K-081 那三处改动没有入库的变异记录；它那 21 项里活了 5 项 | 测试多 5 条钉住（提交 %(q)s，先红后绿）；其中钉轮询间隔的那一条第一次没钉住（H-204，提交 %(q3)s 改）；它那 21 项原样重跑：18 项那一批先在 %(h8)s 上是变红 %(m2b1)d、存活 %(m2b2)d（M15），提交 %(q3)s 改了那条断言之后在它的干净检出上是 %(m2)s，补做的 3 项里 M08、M17 都红（M19 见上面「第二次复核之后的变异」）；作者又补一批 E01–E06（patches/mutate-r38e.py）：%(e)s |
| 7 | 「第四遍的作者」「第五遍的作者」读起来像两个人 | 改了 |
| 8 | fresh_boot_evidence.py 的 sqlite3.connect 在 try 外面，连接出错时是 traceback、退出码 1 | 改了（提交 %(q)s）：连接出错也是 4 并说原因；fresh-boot.sh 读不到时那一行也说「读不到」并带原因 |

提交 %(q)s 推上去的时候带着一条红的全量（文档守卫 1 条：我把它接了管道，退出码被盖住了），%(fix)s 改掉，记幻觉日志 H-203；补的断言里有一条没钉住（H-204），%(q3)s 改掉。之后第六遍在 %(h8)s 的干净检出上整套重来（数见「第二次复核之后的变异」「全量」「第六遍」）。"""
R = Path(sys.argv[1]).resolve(); WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M = R / E
F = json.load(io.open("/tmp/r38-run/m26e-facts.json", encoding="utf-8"))
H8 = F["head"]; t = F["t"]; rc = F["rc"]
m2b = {r[1]: r[0] for r in F["m2b_rows"]}
m19 = ("M19（读不到时不说原因）原样重跑时变红" if m2b.get("M19") == "KILLED" else
       "M19（读不到时不说原因）原样重跑时是存活——它的改法是把一句不带原因的 4) 分支插在 *) 之前，而 27e718e3 已经先加了一句带原因的 4) 分支，插入的那句被它挡在后面、根本轮不到执行，不是测试没守住；同一个意思作者的 E02（把带原因的那一句删掉）变红")
rows = F["rows"]
def table_rows(rs):   # 每行：名字、退出码、一致与否、用时秒、RESULT 行（只留到被测的提交为止；试验目录的路径不进表）
    out = []
    for r in rs:
        t = r[4]
        if "（repo" in t:
            t = t[:t.index("（repo")] + "（repo " + t.split("（repo ", 1)[1].split("；")[0].rstrip("）") + "）"
        out.append("| %s | rc=%s，%s%s | %s 秒 |" % (r[0], r[1], r[2], ("；" + t) if t else "", r[3]))
    return "\n".join(out)
S6 = table_rows(rows)
p = (M / "README.md").read_text(encoding="utf-8")
out = p


def sub(old, new):
    global out
    assert out.count(old) == 1, (out.count(old), old[:70])
    out = out.replace(old, new)


def after_line(prefix, new):
    global out
    L = out.split("\n")
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    L[hit[0] + 1:hit[0] + 1] = new.split("\n")
    out = "\n".join(L)


def append_line(prefix, text):
    global out
    L = out.split("\n")
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    l = L[hit[0]].rstrip()
    assert l.endswith(" |") or not l.endswith("|"), l[-40:]
    L[hit[0]] = (l[:-2].rstrip() + text + " |") if l.endswith(" |") else (l + text)
    out = "\n".join(L)


# ---- 标题、一句话结论、怎么做的
sub("（2026-12-11 07:23–13:51，分支 " + T("p10-r38-clone-source") + "，PR #70；", "（2026-12-11 07:23–%s，分支 " % F["r9"]["t_acc"] + T("p10-r38-clone-source") + "，PR #70；")
sub("返修之后另请一位审查者复核，见「只读审查」一节）", "返修之后另请一位审查者复核了两次，见「只读审查」一节）")
append_line("**一句话结论**", " 第二次复核（通过，必改 0 条、不阻塞 8 条）之后又改了出错时的两处说明并补 5 条测试（%s）；第六遍在 %s 的干净检出上整套重来，清单 %d 步一致、%d 步不一致——不过的是第 7 步：界面核对第 3 项点错了一行（K-082，判据脚本自己的毛病，见「第七遍」）；重跑时查出补的断言里有一条钉不住轮询间隔，提交 %s 改了那一行测试，用到它的三批变异和全量在它的干净检出上又跑了一遍；提交 %s 修了第 7 步的那一下之后，第七遍在最终提交 %s 上整套重来，清单 14 步全部和期望一致；第三次复核（通过，必改 0 条、不阻塞 7 条）之后又给 goto_team 的测试加了钉（提交 %s），第八遍在最终提交 %s 上第 2 步不过（A4-worker 偶发：Chief 在 180 秒里没把第一件活派出去，K-019 那一类），第九遍在同一个提交上整套重来，清单 14 步全部和期望一致。" % (T("27e718e3"), T(H8), F["acc_same"], F["acc_diff"], T(F["head2"]), T("a92f74d1"), T("a92f74d1"), T("a592d613"), T("a592d613")))
append_line("| 被测 |", "；第二次复核之后三个：出错时的说明和测试一个，它的文档守卫一个，钉住轮询间隔的断言一个")
append_line("| 检出 |", "；第二次复核之后第六遍的清单和前几批变异在 /tmp/bot-wt/r38q（%s）上，同样（20 单元同样没有重跑）；之后用到 crash_probe_test.py 的三批变异和全量在 /tmp/bot-wt/r38q2（%s，只改了一行测试）上；第七遍、第八遍、第九遍在同一个检出（%s；第八遍之前换成 %s）上" % (T(H8), T(F["head2"]), T("a92f74d1"), T("a592d613")))
append_line("| 驱动 |", "；第二次复核之后：%s（第六遍：以前各批变异原样重跑、作者新的一批、全量、清单；20 单元不重跑）；第七遍：%s、第八遍和第九遍：%s（都是全量、清单）" % (T("patches/rerun-6.sh"), T("patches/rerun-7.sh"), T("patches/rerun-8.sh")))
sub("全量到 16:05:09；清单到 16:25:30 |",
    "全量到 16:05:09；清单到 16:25:30。第二次复核 16:40–16:58；处置 17:00–17:04（提交 %s、%s）；第六遍 %s 起跑：四批 87 项到 %s、开场判据的变异到 %s、复核第一轮那 9 处到 %s、它的 33 项到 %s、重做的 2 项到 %s；清单到 %s；钉住轮询间隔的断言（提交 %s，17:36）之后第二段 %s 起跑：第二轮 18 项到 %s、补做 3 项到 %s、E01–E06 到 %s；全量到 %s。第七遍（提交 %s 修了第 7 步，K-082）%s 起跑：全量到 %s、清单到 %s。第三次复核 18:39–18:46；提交 %s（18:53）；第八遍 %s 起跑：全量到 %s、清单到 %s；第九遍 %s 起跑：全量到 %s、清单到 %s |" % (
    T("27e718e3"), T(H8), F["t0"], t["m87"], t["a3"], t["k9"], t["y33"], t["redo"], t["acc"], T(F["head2"]), F["t02"], t["m2"], t["m2b"], t["e"], t["full"], T("a92f74d1"), F["r7"]["t0"], F["r7"]["t_full"], F["r7"]["t_acc"], T("a592d613"), F["r8"]["t0"], F["r8"]["t_full"], F["r8"]["t_acc"], F["r9"]["t0"], F["r9"]["t_full"], F["r9"]["t_acc"]))
sub("之后的提交只收证据、补文档，见 PR #70 的正文。",
    "| %s | 16:40:16 | 第四遍、第五遍的证据入库；只读复核的记录和 10 条意见的处置表；K-081 的诊断材料和已知缺陷那一行；幻觉日志 H-200 到 H-202 |\n"
    "| %s | 17:03:50 | 第二次复核之后改判据的两处出错说明（读不到委派状态时那一行说「读不到」并带原因；连接出错也算读不到、退出码 4），测试多 5 条，pytest 行 442 → 447。**这个提交带着一条红的全量推上去了**（文档守卫 1 条，见下一行和幻觉日志 H-203） |\n"
    "| %s | 17:04:25 | 修 ACCEPTANCE 的 pytest 行（同一行里 crash_probe_test.py 的旧说法和新的条数矛盾）；文档守卫 32 passed |\n"
    "| %s | 17:36:39 | 钉住轮询间隔的那条断言连着换行符一起比（之前「3000」是「30000」的子串，复核者的 M15 照样存活；先红后绿）。只动一行测试，收集到的条数不变 |\n"
    "\n再往后的提交只收证据、补文档，见 PR #70 的正文。" % (T("6e5d3d69"), T("27e718e3"), T(H8), T(F["head2"])))
# ---- 先红后绿
after_line("| 改完之后，五个文件（连着 " + T("fresh_boot_a10_test.py"),
           "| 第二次复核之后补测试的第一版（两个文件，对着复核时的提交 %s） | red-11-pin-and-reason-first-version.txt | 2 failed, 81 passed in 0.49s（红的是「读不到时那一行说什么」「连接出错是 4 并说原因」；另 3 条是钉住时间常数和返回不清掉的，对着现行代码本来就是绿的） |\n"
           "| 改完之后，两个文件 | green-12-pin-and-reason.txt | 83 passed in 0.45s |\n"
           "| 提交 %s 之后三个文档守卫（那一个提交是带着一条红的推上去的，H-203） | guard-after-q2.txt | 32 passed in 1.59s（这是 %s 之后的） |\n"
           "| 钉住轮询间隔的断言，对着复核者的 M15（3000 改成 30000）：改之前 | red-13-pin-interval-first-version.txt | 6 passed（钉不住：「3000」是「30000」的子串，H-204） |\n"
           "| 改之后（不带变异；再对着同一个变异） | green-13-pin-interval.txt | 6 passed；对着变异 1 failed, 5 passed |\n"
           "| 提交 %s 之后三个文档守卫 | guard-after-q3.txt | 32 passed |" % (T("6e5d3d69"), T("27e718e3"), T(H8), T(F["head2"])))
# ---- 假令牌那一句：定稿时现算
TOK = "ghp_" + "NOTAREALSECRET"
cnt = {}
for root, _, files in os.walk(M):
    for f in files:
        q = Path(root) / f
        if q.name in ("README.md", "SHA256SUMS") and q.parent == M:
            continue
        if q.suffix in (".txt", ".md", ".py", ".sh", ".out"):
            n = sum(1 for l in q.read_text(encoding="utf-8", errors="strict").splitlines() if TOK in l)
            if n:
                cnt[os.path.relpath(q, M)] = n
a = out.index("reviews/review-1-notes.md 里也引了 1 处（审查者的笔记，原样收进）；")
b = out.index("一共 8 处，都不是凭证。", a) + len("一共 8 处，都不是凭证。")
lst = "、".join("%s %d" % (T(k), v) for k, v in sorted(cnt.items()))
out = out[:a] + ("别的 %d 个文件里还有 %d 行在引它（%s），都是审查者的笔记、生成脚本的源码和测试第一版的输出在引；本页自己也有几处。都不是凭证。"
                  % (len(cnt), sum(cnt.values()), lst)) + out[b:]
selfn = sum(1 for l in out.split("\n") if TOK in l)
out = out.replace("本页自己也有几处。都不是凭证。", "本页自己有 %d 行。都不是凭证。" % selfn)
# ---- K-081 的诊断：第二次复核补正
sub("用不用 " + T("ask_user") + " 卡看模型：第 3 遍没用（那一遍 W1 被切断之后，在下一次启动时续跑完，13:21:22 了结），这一遍用了。",
    "用不用 " + T("ask_user") + " 卡看模型：第 3 遍没用，这一遍用了。**（第二次复核之后补正）**两遍的 02b 安顿都点过 1 次 Continue（%s、%s；引文和读法在 k081-diag/02b-settle-continue.txt）：第 3 遍的 W1 是在那次安顿里了结的（13:21:22，安顿 13:21:03–13:21:28），不是原来写的「在下一次启动时续跑完」；第 4 遍点过之后 W1 还是没有做完。所以更准确的说法是：带着没回答的提问时，点 Continue 也不续跑——这是推断（那一次 Continue 是不是点在 W1 这件委派上，入库材料里看不出来）。"
    % (T("rerun-accept-2/out/02b-settle.txt"), T("rerun-accept-4/out/02b-settle.txt")))
sub("这件委派会一直停在 waiting，下一次启动也不续跑；这时 Chief 手动 New part 一直被拒",
    "这件委派会一直停在 waiting，下一次启动也不续跑（带着没回答的提问时，安顿里点 Continue 也不续跑——推断）；这时 Chief 手动 New part 一直被拒")
# ---- 改了什么的文件表：第二次复核之后又改的两个脚本
after_line("| 测试 | " + T("fresh_boot_evidence_test.py") + " 多 7 条",
           "| scripts/" + T("fresh_boot.sh") + "、scripts/" + T("fresh_boot_evidence.py") + "（第二次复核之后，" + T("27e718e3") + "） | A4.1 读不到这件委派的状态（退出码 4）时单独一行「读不到……」并带原因；work_status 把连接也放进 try，连接出错是 4 并说原因。测试多 5 条（" + T("fresh_boot_evidence_test.py") + " 74 → 77、" + T("crash_probe_test.py") + " 4 → 6） |")
# ---- 变异：新小节
sub("\n## 全量\n",
    "\n### 第二次复核之后的变异（第六遍：%s 上是清单和前几批；%s 上是第二轮的 18 + 3 项、E01–E06 和全量）\n\n"
    "以前各批原样重跑（%s 的干净检出 /tmp/bot-wt/r38q 上）：四批 87 项变红 70、存活 0、跳过 17（跳过的是老批里锚点过期的，意思都重做进了新批）；开场判据 4 项都变红（基线 %s）；复核第一轮的 9 处 9 项都变红（基线 %s）；复核者的 33 项变红 31、存活 0、跳过 2（Y24、Y33；照原意重做 2 项都变红）。\n\n"
    "复核者第二轮的 18 项（reviews/recheck-2-mut2.py）先在 %s 上跑过一遍：变红 15、存活 1、跳过 2——活的是 M15（轮询间隔 3000 → 30000）：我补的那条断言比的是子串「3000」，「30000」里也带着它，钉不住（H-204）；跳过的 M08、M17 是它的脚本里锚点不唯一，由它补做的 3 项（recheck-2-mut2b.py）覆盖。提交 %s 把断言改成连着换行符一起比之后，在它的干净检出 /tmp/bot-wt/r38q2 上重跑：18 项变红 %d、存活 %d、跳过 2；补做的 3 项里 M08（只等一次）、M17（求值出错时清掉上一次的返回，现在有用例了）都红；%s。\n\n"
    "作者的一批 E01–E06（patches/mutate-r38e.py；基线 %s）在 %s 上：%s（连接挪回 try 外面、删掉「读不到」那一行、每次等 30 秒、最多等 400 次、成功时只带回返回的前 10 个字、读不到时不打原因）。这一批的脚本第一次跑（在 %s 上）自己报错了：E01 改出来的是缩进错，pytest 报的是 error，脚本取汇总行时取空了；脚本改过才有这一份。记录：mutations/on-%s-*.txt、on-%s-*.txt、rerun-6-driver.out、rerun-6b-driver.out。\n\n## 全量\n"
    % (T(H8), T(F["head2"]), T(H8), F["a3_base"], F["k9_base"], T(H8), T(F["head2"]), F["m2"][1], F["m2"][2], m19, F["e_base"], T(F["head2"]),
       ("%d 项都变红" % F["e"][1]) if F["e"][2] == 0 else ("变红 %d、存活 %d" % (F["e"][1], F["e"][2])), T(H8), F["head2"], H8))
sub("\n## 重跑（都是作者做的）\n",
    "\n%s 的干净检出上：%s；pass=15 fail=0（mutations/on-%s-pytest.txt、on-%s-model-check.txt）。比 %s 多 5 条：%s 74 → 77 条、%s 4 → 6 条。%s 上也有一遍全量（同一批测试，447 passed；那一遍的 M15 还活着，见上面）。第六遍的第二段和这一遍的清单是同时在跑的：它收尾时数到的 Xvfb=1、应用=6、引擎=1 是清单那边的，不是它留下的（第三次复核第 3 条）。\n\n## 重跑（都是作者做的）\n"
    % (T(F["head2"]), F["pytest"], F["head2"], F["head2"], T("c246752e"), T("fresh_boot_evidence_test.py"), T("crash_probe_test.py"), T(H8)))
# ---- 第六遍
sub("\n## 截图\n",
    "\n### 第六遍（%s；第二次复核之后，出错时的说明改了之后整套重来）\n\n"
    "%s 起跑；四批 87 项、开场判据、复核第一轮那 9 处、它的 33 项和重做的 2 项到 %s；清单 %s–%s：和期望一致的步骤 %d、不一致的步骤 %d，accept 自己的 rc=%d；%s。之后在 %s 上（只改了一行测试）重跑了第二轮的 18 + 3 项、E01–E06 和全量（%s–%s）。\n\n"
    "| 步 | 结果 | 用时 |\n|---|---|---|\n%s\n\n"
    "第 2 步 02b 安顿那一行：%s。第 11、12 步克隆核对的两行：%s。这一遍正常路径的输出和第五遍逐项相同——%s 改的只是出错时的说明，有测试守着（「读不到」那一行在入库的几遍里没有真的出现过）。清单是在 %s 上跑的；之后提交 %s 只改了一行测试，脚本相同。第 7 步不过的原因和第七遍见下一节。\n"
    % (T(H8), F["t0"], t["redo"], t["full"], t["acc"], F["acc_same"], F["acc_diff"], F["accept_rc"], F["end"].split(" 负载")[0], T(F["head2"]), F["t02"], F["end2"].split()[-1], S6,
       F["step02b"][0] if F["step02b"] else "（没有安顿那一行）", "；".join("第 %s 步克隆到的提交 %s，被测的提交 %s，%s" % (i + 11, c[0], c[1], c[2]) for i, c in enumerate(F["chk"])), T("27e718e3"), T(H8), T(F["head2"])))
# ---- 第七遍（第 7 步不过之后：K-082，在最终提交上整套重来）
R7 = F["r7"]
H8C = T(R7["head"])
S7 = table_rows(R7["rows"])
S07 = "；".join(l for l in R7["step07"] if l.startswith(("R3", "RESULT")))
CHK7 = "；".join("第 %s 步克隆到的提交 %s，被测的提交 %s，%s" % (i + 11, c[0], c[1], c[2]) for i, c in enumerate(R7["chk"]))
sub("第 7 步不过的原因和第七遍见下一节。",
    "第 7 步不过的原因和第七遍见下一节。\n\n"
    "### 第七遍（%(h8c)s；第 7 步不过之后，在最终提交上整套重来）\n\n"
    "**第六遍第 7 步不过的原因（K-082，判据脚本自己的毛病，不是产品的问题）。** 第六遍清单第 7 步（界面三处核对）rc=1，R3 FAIL「设置窗里没有打开 Team 页」；"
    "之后在同一个试验 home 上把这一步单独重跑 3 遍，3 遍都是同一个结果（step07-rerun/before-fix-1.txt 到 3.txt；驱动 step07-run.sh）。"
    "原因：%(script)s 的 goto_team 用探针的「按文字点」，它先比整段文字，比不上再退到「包含」；设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上，于是退到「包含」——"
    "那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行先被命中，点过去开的是聊天页（诊断脚本 r3-debug.sh 的输出在 k082-diag/diag.txt：点之前可见的标题里有「Team」，点「Team」之后开的是 Connect 那一页）。"
    "成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以以前一直没露出来。\n\n"
    "修法（提交 %(q4)s）：按「第一行正好是 Team」找左栏那一项的坐标再点（和认设置窗开没开是同一个比法）；点了页面没切过去就再点，最多三次。"
    "新测试 scripts/tests/ui_footprint_goto_team_test.py 3 条（把函数切下来接在假的探针上用 bash 跑）：对着改之前的函数 3 failed（tdd/red-14-goto-team-first-version.txt），改之后 3 passed（tdd/green-14-goto-team.txt）；"
    "文档守卫和它一起 35 passed（tdd/guard-after-q4.txt）。改之后在同一个试验 home 上单独重跑这一步 3 遍都过（step07-rerun/after-fix-1.txt 到 3.txt：R3 OK，Bot 的预设下拉里没有插件的预设）。那三遍是 18:02–18:04 带着当时还没提交的改动跑的（提交 %(q4)s 是 18:04:46 才打的）；文件抬头的「被测提交 e95721d1」是改动之前的提交。产品代码没动。\n\n"
    "第七遍在 %(ck)s（%(h8c)s）上：%(t0)s 起跑；全量 %(pytest)s；model_check %(mc)s；清单 %(ta)s–%(tb)s：和期望一致的步骤 %(same)d、不一致的步骤 %(diff)d，accept 自己的 rc=%(rc)d；%(end)s。\n\n"
    "| 步 | 结果 | 用时 |\n|---|---|---|\n%(rows)s\n\n"
    "第 2 步 02b 安顿那一行：%(s02b)s。第 7 步：%(s07)s。第 11、12 步克隆核对的两行：%(chk)s。"
    "变异记录沿用第六遍的两段（d5ed77e4 和 e95721d1 上）：那些脚本和测试在 %(h8c)s 上没有变；K-082 的三条新测试对着改之前的函数是红的。第七遍的截图 %(png)d 张（rerun-accept-7/），构成相同。作者打开看过 4 张：\n\n@@SHOTS7@@\n"
    % {"h8c": H8C, "script": T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"), "q4": T("a92f74d1"), "ck": "/tmp/bot-wt/r38q2",
       "t0": R7["t0"], "pytest": R7["pytest"], "mc": R7["mc"], "ta": R7["t_full"], "tb": R7["t_acc"], "same": R7["acc_same"], "diff": R7["acc_diff"],
       "rc": R7["accept_rc"], "end": R7["end"].split(" 负载")[0], "rows": S7,
       "s02b": R7["step02b"][0] if R7["step02b"] else "（没有安顿那一行）", "s07": S07, "chk": CHK7, "png": R7["png"]})
# ---- 第三次复核之后（提交 T）和第八遍
R8, T3 = F["r8"], F["t3"]
H8D = T(R8["head"])
S8 = table_rows(R8["rows"])
R9 = F["r9"]
S9 = table_rows(R9["rows"])
S09 = "；".join(l for l in R9["step07"] if l.startswith(("R3", "RESULT")))
CHK9 = "；".join("第 %s 步克隆到的提交 %s，被测的提交 %s，%s" % (i + 11, c[0], c[1], c[2]) for i, c in enumerate(R9["chk"]))
S08 = "；".join(l for l in R8["step07"] if l.startswith(("R3", "RESULT")))
CHK8 = "；".join("第 %s 步克隆到的提交 %s，被测的提交 %s，%s" % (i + 11, c[0], c[1], c[2]) for i, c in enumerate(R8["chk"]))
EIGHTH = """\n### 第三次复核之后（提交 %(t)s）\n\n**第三次复核（同一位审查者，在 %(r)s 上，18:39–18:46）：通过；必改 0 条，不阻塞 7 条**（结论在 reviews/recheck-3.md；逐条和处置见「只读审查」）。第 6 条：%(t0c)s 补的三条测试没钉住 goto_team 的成功条件、点的坐标和每轮等的次数（把条件改成恒真、把坐标固定成 1 1，测试照样过），成员 Bot 要是正好叫「Team」还是会先点到侧栏里它的会话行。处置（提交 %(t)s）：找左栏那一项时取页面顺序里最后一个同名的钮（设置窗画在侧栏之后）；测试 3 → 8 条——成功的条件、点的坐标、每轮 10 次（每次 0.5 秒）、最多 3 轮都钉住，页面切得慢（点了之后第 7 次读才看到）也算这一轮成功、不再重点。假探针不执行页面里的表达式，所以条件和坐标靠静态断言钉。先红后绿：对着改之前的函数 %(red)s（tdd/red-15-goto-team-pin-first-version.txt），改之后 %(green)s（tdd/green-15-goto-team-pin.txt）；提交之后文档守卫和这三条一起 %(guard)s（tdd/guard-after-t.txt）。\n\n**变异（%(t)s 的分支工作树上，提交之前跑的，内容相同；作者做的）。** 复核者的 15 项（reviews/recheck-3-mut3.py）在 %(t)s 上：%(m3)s——跳过的 4 项里 G01、G02、G05 是 goto_team 的写法变了、它的锚点对不上，照原意对着现在的写法重做（patches/mutate-r38f.py）%(redo)s；W04（每次等 30 秒）在它自己的记录里（在 %(r)s 上）也是跳过——锚点对不上，不是活了；「sleep 3」由 test_the_wait_is_at_most_two_minutes 钉着。它的补做 4 项（reviews/recheck-3-mut3b.py）在 %(t)s 上：%(m3b)s——原来活的 G07（每轮只等 1 次）、G09（成功条件恒真）、G10（坐标固定成 1 1）现在都变红（mutations/on-%(t)s-mut3.txt、on-%(t)s-mut3b.txt、on-%(t)s-mut3-redo.txt）。它第二轮的 18 项和补做的 3 项在 %(r)s 上原样重跑（它自己做的，reviews/recheck-3-out/）：18 项 %(rv2)s，补做的 3 项 %(rv2b)s，和入库记录逐行相同。\n\n**第八遍（最终提交 %(h8d)s 的干净检出 %(ck)s）：清单第 2 步不过。** %(t0)s 起跑；全量 %(pytest)s；model_check %(mc)s；清单 %(ta)s–%(tb)s：和期望一致的步骤 %(same)s、不一致的步骤 %(diff)s（02-fresh-boot），accept 自己的 rc=%(rc)d——02b 到 07 没有跑（没有可用的 home）；%(end)s。\n\n| 步 | 结果 | 用时 |\n|---|---|---|\n%(rows)s\n\n不过的是 A4-worker：「A4 FAIL: marker not written in 180s」。逐会话诊断：Chief 的会话（main）里只有 list_bots、list_capabilities、list_connectors、list_secrets 这些查询，marker_calls 是空的，reason=no-marker-call；A4.1 读不到 W1（协调库里没有这件委派，no-such-work）。也就是这一次模型在 180 秒里没把第一件活派出去——不是判据漏认写入方式，也不是提交 %(t)s 的问题（它只动了第 7 步的脚本和那条测试，没碰第 2 步的）。这是 K-019 那一类偶发（本轮 9 遍里出现 1 次）；现场：rerun-accept-8/out/02-fresh-boot.txt。同一个提交整套重来见下面。\n\n**第九遍（同一个提交 %(h8d)s；干净检出 %(ck9)s）。** %(t09)s 起跑；全量 %(pytest9)s；model_check %(mc9)s；清单 %(ta9)s–%(tb9)s：和期望一致的步骤 %(same9)d、不一致的步骤 %(diff9)d，accept 自己的 rc=%(rc9)d；%(end9)s。\n\n| 步 | 结果 | 用时 |\n|---|---|---|\n%(rows9)s\n\n第 2 步 02b 安顿那一行：%(s02b9)s。第 7 步：%(s079)s。第 11、12 步克隆核对的两行：%(chk9)s。变异记录：第六遍的两段加上 %(t)s 上 goto_team 的那一批；别的脚本和测试没有变。第九遍的截图 %(png9)d 张（rerun-accept-9/），作者打开看过 4 张：\n\n@@SHOTS9@@\n"""
sub("\n24 张，都在 rerun-accept/ 下：",
    (EIGHTH % {"t": H8D, "r": T("e7ef6275"), "t0c": H8C, "red": T3["red15"], "green": T3["green15"], "guard": T3["guard_t"],
               "m3": ("变红 %d、存活 %d、跳过 %d" % tuple(T3["m3_on_t"][1:])), "redo": ("3 项都变红" if T3["m3_redo"] == [3, 3, 0, 0] else str(T3["m3_redo"])),
               "m3b": ("4 项都变红" if T3["m3b_on_t"][1] == 4 and T3["m3b_on_t"][2] == 0 else str(T3["m3b_on_t"])),
               "rv2": ("变红 %d、存活 %d、跳过 %d" % tuple(T3["rv_mut2_on_head"][1:])), "rv2b": ("变红 %d、存活 %d（M19）" % (T3["rv_mut2b_on_head"][1], T3["rv_mut2b_on_head"][2])),
               "h8d": H8D, "ck": R8["checkout"], "t0": R8["t0"], "pytest": R8["pytest"], "mc": R8["mc"], "ta": R8["t_full"], "tb": R8["t_acc"],
               "same": R8["acc_same"][0], "diff": R8["acc_diff"][0], "rc": R8["accept_rc"], "end": R8["end"].split(" 负载")[0],
               "ck9": R9["checkout"], "t09": R9["t0"], "pytest9": R9["pytest"], "mc9": R9["mc"], "ta9": R9["t_full"], "tb9": R9["t_acc"],
               "same9": R9["acc_same"][0], "diff9": R9["acc_diff"][0], "rc9": R9["accept_rc"], "end9": R9["end"].split(" 负载")[0], "rows9": S9,
               "s02b9": R9["step02b"][0] if R9["step02b"] else "（没有安顿那一行）", "s079": S09, "chk9": CHK9, "png9": R9["png"], "ph": T3["pytest_head"], "mch": T3["mc_head"],
               "rows": S8, "s02b": R8["step02b"][0] if R8["step02b"] else "（没有安顿那一行）", "s07": S08, "chk": CHK8, "png": R8["png"]}) + "\n## 截图\n\n24 张，都在 rerun-accept/ 下：")
RECHECK3 = """**第三次复核（同一位审查者，在 %(r)s 上，18:39–18:46；结论在 reviews/recheck-3.md）：通过；必改 0 条，不阻塞 7 条。** 它实跑的基线：九个测试文件 160 passed、7 subtests，model_check 15/0。它核过没问题的：上一轮 8 条都到位（K-081 诊断的补正读法对）；K-082 的诊断成立、修法不藏该红的（goto_team 只是导航，第 3 项的判据在它之后照旧判，三次都切不过去仍然判不过）；M19 的说法成立；它第二轮的 18 项在 %(r)s 上原样重跑 16 红、0 活、2 跳过，补做的 3 项和入库记录逐行相同，原来活的 M09、M15、M16、M17 现在都红；各文档的数都对得上（全量 450、第七遍 14 步一致、第六遍 13 一致 1 不一致、已知缺陷 81 条、幻觉日志 205 条）；文件数和假令牌那一句是现算的；没有新占位；五个提交新增 4371 行没有密钥。它另写了 19 项针对新改动（reviews/recheck-3-mut3.py、recheck-3-mut3b.py）：15 红、4 活（G07、G09、G10 是 goto_team 的，第 6 条）、一项跳过（W04）。它没核的：全量、清单整遍、20 单元（只看了入库输出）；新收的 47 张截图只看了 1 张；17:41:50 机器上那 1 个 Xvfb、6 个应用进程、1 个引擎是谁的——是第六遍的清单，那一段和它同时在跑（见「第二次复核之后的变异」）。

不阻塞的 7 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | 证据页把第二次复核记在 %(h8)s 上（实际在 %(r2)s）；「在 %(h8)s 上 18 项那一批 16 项都变红」不对（那是 %(h2)s 上的） | 改了：那三处写 %(r2)s；第 6 行拆成 %(h8)s 上 15 红、M15 存活和 %(h2)s 上 16 红 |
| 2 | 第六遍、第七遍两张步骤表是坏的（用时是空的，结果只剩退出码） | 改了取数：每行是「rc=…，一致；RESULT 行」和用时 |
| 3 | 「（17:36:50–引擎=1）」取错了字段；那一段收尾数到的 Xvfb=1、应用=6、引擎=1 没说明是谁的 | 改了：结束时刻取对；写明那一段和第六遍的清单同时在跑，那些是清单那边的 |
| 4 | 「## 截图」的标题丢了，第一遍到第六遍的截图说明挂到了「第七遍」底下 | 标题补回来了 |
| 5 | RELEASE-NOTES 最上面一节多了标点（「改了什么：；」「另记。；」） | 改了 |
| 6 | goto_team 的三条测试没钉住成功条件和点哪儿；每轮等的次数没钉住；成员 Bot 要是正好叫「Team」还是会被先点到 | 提交 %(t)s：同名的钮取页面顺序里最后一个；测试 3 → 8 条，先红后绿；它的 G07、G09、G10 现在都红，锚点对不上的 G01、G02、G05 照原意重做都红（见「第三次复核之后」） |
| 7 | step07-rerun/after-fix-*.txt 抬头的「被测提交 %(h2)s」不准（那三遍是带着还没提交的改动跑的） | 在「第七遍」那一节写明了 |
"""
sub("第四遍的作者没有逐张打开看（那一遍的第 5 步不过，结论不靠截图）。第五遍的作者打开看过 3 张（同上三处）",
    "第四遍的 24 张作者没有逐张打开看（那一遍的第 5 步不过，结论不靠截图）。第五遍的 24 张里作者打开看过 3 张（同上三处）")
sub("\n## 只读审查（合并前）\n",
    "第六遍又收了 24 张（rerun-accept-6/），构成相同；作者打开看过同样三处：\n\n@@SHOTS6@@\n\n## 只读审查（合并前）\n")
# ---- 只读审查：第二次复核

sub("\n## 没做的\n", (RECHECK2 % {"r2": T("6e5d3d69"), "m2b1": F["m2_before"][1], "m2b2": F["m2_before"][2], "h8": T(H8), "q": T("27e718e3"), "fix": T(H8), "q3": T(F["head2"]), "m2": ("%d 项都变红" % F["m2"][1]) if F["m2"][2] == 0 else ("变红 %d、存活 %d" % (F["m2"][1], F["m2"][2])),
                                      "e": ("%d 项都变红" % F["e"][1]) if F["e"][2] == 0 else ("变红 %d、存活 %d" % (F["e"][1], F["e"][2]))}) + "\n" + (RECHECK3 % {"r": T("e7ef6275"), "r2": T("6e5d3d69"), "h8": T(H8), "h2": T(F["head2"]), "t": H8D}) + "\n## 没做的\n")
# ---- 没做的
sub("- 只读复核之后的提交 " + T("b9abbf4e") + "、" + T("c246752e") + " 上没有重跑 20 单元：",
    "- " + T("b9abbf4e") + "、" + T("c246752e") + "、" + T(H8) + " 上都没有重跑 20 单元：")
sub("- 第四遍的截图（24 张）作者没有逐张打开看；那一遍的第 5 步不过，结论不靠截图。\n",
    "- 第四遍的截图（24 张）作者没有逐张打开看；那一遍的第 5 步不过，结论不靠截图。\n"
    "- 第四遍安顿里那一次 Continue 是不是点在 W1 这件委派上，入库材料里看不出来；「带着没回答的提问时点 Continue 也不续跑」是推断。\n"
    "- A4.1「读不到」那一行（第二次复核之后加的）只有测试守着，入库的几遍里没有真的出现过。\n"
    "- 复核者第二轮的 M19（读不到时不说原因）在原样重跑里是存活：它的改法把一句不带原因的分支插在 *) 之前，被新加的带原因的那一句挡在后面、轮不到执行；同一个意思由作者的 E02 覆盖。\n"
    "- 第六遍的清单在 " + T(H8) + " 上跑；之后的 " + T(F["head2"]) + " 只改了一行测试，清单没有再跑一遍。\n")
# ---- 第七遍和 K-082：提交表、先红后绿、没做的、文件表、复现
sub("\n\n再往后的提交只收证据、补文档，见 PR #70 的正文。",
    "\n| %s | 18:04:46 | 界面核对的第 3 项：打开 Team 页的那一下改成按左栏那一项的坐标点、点错会再点（K-082，第六遍清单第 7 步不过的原因）；新测试 3 条，pytest 行 447 → 450。产品代码没动 |\n\n再往后的提交只收证据、补文档，见 PR #70 的正文。" % H8C)
after_line("| 提交 " + T(F["head2"]) + " 之后三个文档守卫",
           "| 打开 Team 页的那一下（K-082），对着改之前的函数 | red-14-goto-team-first-version.txt | 3 failed in 0.05s（三条都红：还在按文字点、只点一次、不重试） |\n"
           "| 改之后 | green-14-goto-team.txt | 3 passed in 0.04s |\n"
           "| 提交 %s 之后文档守卫和这三条一起 | guard-after-q4.txt | 35 passed in 1.62s |" % H8C)
sub("- 第六遍的清单在 " + T(H8) + " 上跑；之后的 " + T(F["head2"]) + " 只改了一行测试，清单没有再跑一遍。",
    "- 清单没有在 " + T(F["head2"]) + "（只改了一行测试）上再跑；第七遍的清单在最终提交 " + H8C + " 上，14 步一致。")
# ---- 文件表、文件数
sub("| tdd/ | 先红后绿的 8 个输出（见上面那张表） |", "| tdd/ | 先红后绿的输出（见上面那张表） |")
sub("| reviews/ | 第一位只读审查者的进度笔记",
    "| mutations/（第六批）、rerun-6-driver.out、rerun-6b-driver.out、rerun-accept-6/ | 第六遍：清单和前几批变异在 %s 上（87 项、开场判据、9 处、33 项、重做 2 项，和钉住之前那一遍 18 项的记录），第二轮的 18 + 3 项、E01–E06、全量和 model_check 在 %s 上；两段驱动的输出；清单的汇总和各步输出与截图 |\n"
    "| reviews/（第二次复核） | recheck-2.md（结论）、recheck2-prompt.md（实际发出的任务书）、recheck-2-mut2.py 和 recheck-2-mut2b.py（它的 21 项）、recheck-2-out/（它在 %s 上的输出） |\n"
    "| k081-diag/02b-settle-continue.txt | 第二次复核指出的两条入库证据的引文和读法 |\n"
    "| patches/（第二次复核之后） | rerun-6.sh、rerun-6b.sh、mutate-r38e.py、add-tests-r38f.py、fix-r38f.py、fix-pin-r38g.py、acc-447.py、docs-r38h.py、docs-r38i.py、mk26d.py、mk26facts-d.py、mkprbody3.py、recheck3-prompt.md、msg-q.txt、msg-q2.txt 等 |\n"
    "| reviews/ | 第一位只读审查者的进度笔记" % (T(H8), T(F["head2"]), T("6e5d3d69")))
old = [l for l in out.split("\n") if l.startswith("共 446 个文件，另有本页和 SHA256SUMS（447 行）")]
assert len(old) == 1
n = 0
for root, _, files in os.walk(M):
    for f in files:
        if Path(root) == M and f in ("README.md", "SHA256SUMS"):
            continue
        n += 1
sub(old[0], "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一页定稿时现算的；复核第 5 条：以前是在最后几个脚本入库之前写的）。.log 文件被 .gitignore 挡着没收（demo.log、walk.log 等），内容都在各自的输出里。" % (n, n + 1))
# ---- 复现
sub("bash patches/rerun-5.sh /path/to/clean-checkout     # 第五遍，提交 c246752e\n",
    "bash patches/rerun-5.sh /path/to/clean-checkout     # 第五遍，提交 c246752e\n"
    "# 第二次复核之后（第六批）：作者对 K-081 那三处改动的变异（有存活就退出 1）；总驱动（以前各批变异原样重跑、这一批、全量、清单）\n"
    "python3 patches/mutate-r38e.py /path/to/clean-checkout\n"
    "bash patches/rerun-6.sh /path/to/clean-checkout\n"
    "# 第六遍的第二段（只改了一行测试之后的提交）：第二轮的 18 + 3 项、E01–E06、全量\n"
    "bash patches/rerun-6b.sh /path/to/clean-checkout\n")
sub("| k081-diag/02b-settle-continue.txt | 第二次复核指出的两条入库证据的引文和读法 |\n",
    "| k081-diag/02b-settle-continue.txt | 第二次复核指出的两条入库证据的引文和读法 |\n"
    "| step07-rerun/ | 第六遍清单第 7 步不过之后，在同一个试验 home 上单独重跑这一步的输出：before-fix-*.txt（改之前的脚本，3 遍都不过）、after-fix-*.txt（K-082 之后，3 遍都过）；驱动 step07-run.sh |\n"
    "| k082-diag/、patches/r3-debug.sh | 诊断：设置窗刚打开时可见的标题和左栏各钮、按文字点「Team」之后开了哪一页（诊断脚本的输出和脚本） |\n"
    "| mutations/（第七遍）、rerun-7-driver.out、rerun-accept-7/ | 第七遍在 %s 上：全量和 model_check 的输出、驱动的输出、清单的汇总和各步输出与截图 |\n"
    "| patches/（第七遍） | rerun-7.sh、fix-k082.py、step07-run.sh、acc-450.py 等 |\n" % H8C)
sub("bash patches/rerun-6b.sh /path/to/clean-checkout\n",
    "bash patches/rerun-6b.sh /path/to/clean-checkout\n"
    "# 第七遍（K-082 修了之后，在最终提交上）：全量、清单\n"
    "bash patches/rerun-7.sh /path/to/clean-checkout\n")
# ---- 第三次复核之后：提交表、先红后绿、没做的、文件表、复现
after_line("| " + H8C + " | 18:04:46 |",
           "| %s | 18:53:30 | 界面核对的第 3 项（续）：goto_team 的测试钉住成功的条件、点的坐标和等的次数（第三次复核第 6 条）；同名的钮取页面顺序里最后一个；测试 3 → 8 条，pytest 行 450 → 455。产品代码没动 |" % H8D)
after_line("| 提交 %s 之后文档守卫和这三条一起 |" % H8C,
           "| goto_team 的测试加钉（第三次复核第 6 条），对着改之前的函数 | red-15-goto-team-pin-first-version.txt | 1 failed, 7 passed in 0.07s（红的：「同名取最后一个」还没改；另外 7 条对着当时的函数本来就是绿的） |\n"
           "| 改之后（三个文件） | green-15-goto-team-pin.txt | 69 passed in 142.20s |\n"
           "| 提交 %s 之后文档守卫和这 8 条一起 | guard-after-t.txt | 40 passed in 1.85s |" % H8D)
sub("- 清单没有在 " + T(F["head2"]) + "（只改了一行测试）上再跑；第七遍的清单在最终提交 " + H8C + " 上，14 步一致。",
    "- 清单没有在 " + T(F["head2"]) + "（只改了一行测试）上再跑；第七遍在 " + H8C + " 上 14 步一致，第八遍在最终提交 " + H8D + " 上第 2 步不过（K-019 那一类偶发），第九遍在同一个提交上 14 步一致。")
sub("| patches/（第七遍） | rerun-7.sh、fix-k082.py、step07-run.sh、acc-450.py 等 |\n",
    "| patches/（第七遍） | rerun-7.sh、fix-k082.py、step07-run.sh、acc-450.py 等 |\n"
    "| reviews/（第三次复核） | recheck-3.md（结论）、recheck3-prompt.md（实际发出的任务书）、recheck-3-mut2.py、recheck-3-mut3.py、recheck-3-mut3b.py（它的 18 + 15 + 4 项）、recheck-3-out/（它在 e7ef6275 上的输出） |\n"
    "| mutations/（第三次复核之后、第八遍） | on-a592d613-mut3.txt、-mut3b.txt、-mut3-redo.txt（作者的 goto_team 变异重跑）；on-e7ef6275-pytest.txt、-model-check.txt（PR 头上的全量）；on-a592d613-pytest.txt、-model-check.txt（第八遍的全量）、on-a592d613-pytest-2.txt、-model-check-2.txt（第九遍的全量） |\n"
    "| rerun-8-driver.out、rerun-accept-8/、rerun-9-driver.out、rerun-accept-9/ | 第八遍在 %s 上（清单第 2 步不过，02b 到 07 没跑）和第九遍（同一个提交，整套重来）：驱动的输出、清单的汇总和各步输出与截图 |\n"
    "| patches/（第三次复核之后） | rerun-8.sh、rerun-9.sh、fix-k082b.py、mutate-r38f.py、mut3-on-T.py、mut3b-on-T.py、acc-455.py 等 |\n" % H8D)
sub("bash patches/rerun-7.sh /path/to/clean-checkout\n",
    "bash patches/rerun-7.sh /path/to/clean-checkout\n"
    "# 第三次复核第 6 条之后：复核者的 goto_team 变异里锚点对不上的三项照原意重做；第八遍（最终提交 a592d613）：全量、清单\n"
    "python3 patches/mutate-r38f.py /path/to/clean-checkout\n"
    "bash patches/rerun-8.sh /path/to/clean-checkout\n# 第九遍：第八遍的清单第 2 步不过（K-019 那一类偶发）之后，同一个提交整套重来\nbash patches/rerun-9.sh /path/to/clean-checkout\n")
left = sorted(set(x for x in __import__("re").findall(r"@@[A-Z_0-9]+@@", out)))
assert left == ["@@SHOTS6@@", "@@SHOTS7@@", "@@SHOTS9@@"], left
SHOTS6 = os.environ.get("M26_SHOTS6", "@@SHOTS6@@")     # 看过第六遍的 3 张截图之后用环境变量给进来；真写时不许留着
out = out.replace("@@SHOTS6@@", SHOTS6)
SHOTS7 = os.environ.get("M26_SHOTS7", "@@SHOTS7@@")     # 第七遍的 3 张截图，看过之后用环境变量给进来
out = out.replace("@@SHOTS7@@", SHOTS7)
SHOTS9 = os.environ.get("M26_SHOTS9", "@@SHOTS9@@")     # 第九遍的 4 张截图，看过之后用环境变量给进来
out = out.replace("@@SHOTS9@@", SHOTS9)
print("将写 %sREADME.md +%d 行" % (E, out.count("\n") - p.count("\n")))
if WRITE:
    assert "@@" not in out, [l for l in out.split("\n") if "@@" in l]
    (M / "README.md").write_text(out, encoding="utf-8")
