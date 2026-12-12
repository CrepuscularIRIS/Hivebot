#!/usr/bin/env python3
"""m26 这一页和其它文档的第四批补丁：只读复核之后——提交 L（b9abbf4e）的处置和第四遍（清单第 5 步不过，K-081）、
提交 N（c246752e）改判据之后的第五遍、复核的记录。用法：python3 docs-r38d.py <检出> [--write]
数都从 /tmp/r38-run/m26c-facts.json 读（mk26facts-c.py 产出），清单每一步从入库的 summary.txt 现读；每个补丁要求旧文本恰好出现一次。
写完不许剩占位：复核者看过处置之后的结论出来之后，另起一段补在后面（下一个提交）。"""
import io
import json
import os
import re
import sys
from pathlib import Path

R = Path(sys.argv[1]); W = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
RP = E + "README.md"
KI = "docs/product/KNOWN-ISSUES.md"; AC = "docs/product/ACCEPTANCE.md"; RN = "docs-public/RELEASE-NOTES.md"
PL = "work/p10-product-polish/PLAN.md"; LG = "work/LOG.md"; HL = "docs/product/AI-HALLUCINATION-LOG.md"
F = json.loads(Path("/tmp/r38-run/m26c-facts.json").read_text(encoding="utf-8"))
R4, R5 = F["r4"], F["r5"]
L8, N8 = R4["head"], R5["head"]
assert (L8, N8) == ("b9abbf4e", "c246752e"), (L8, N8)
BT = chr(96)


def read(rel):
    return io.open(R / rel, encoding="utf-8").read()


P = []


def rep(path, old, new):
    P.append((path, old, new))


def tt(G, k):
    return G["t"][k]


LABEL = {"01": "01 pytest", "02": "02 fresh-boot", "02b": "02b 安顿", "03": "03 启动时序", "04": "04 退出码 4", "04b": "04b 安顿",
         "05": "05 崩溃恢复", "06": "06 空闲观感", "07": "07 界面三处核对", "08": "08 fresh-boot（故障注入用的 home）",
         "09": "09-provision-fi", "10": "10 故障注入", "11": "11 干净安装实走", "12": "12 演示"}


def checklist(G, tag):
    """从入库的汇总现读 14 步，按这一页第三遍那张表的写法排。"""
    rows = []
    for l in read(E + "rerun-accept-%d/summary.txt" % tag).splitlines():
        m = re.match(r"^(\S+)\s+rc=(\S+)（期望 (\S+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l)
        if m:
            rows.append((m.group(1), m.group(2), m.group(3), m.group(4), int(m.group(5))))
    assert len(rows) == 14, len(rows)
    t1, t2 = G["t_first_page"], G["t_team_page"]
    nx = int(re.search(r"× (\d+)", G["d_result"]).group(1))
    lines = []
    for name, rc, exp, verdict, secs in rows:
        k = name.split("-")[0]
        if verdict != "一致":
            res = "rc=%s（期望 %s）%s——%s" % (rc, exp, verdict, "；".join(x.strip() for x in G["step05"] if "FAIL" in x or "C8" in x))
        elif k == "01": res = G["py_acc"]
        elif k == "03": res = "第一个 page %s 秒；团队窗口页 %.2f 秒（相差 %.2f 秒）" % (t1, t2, t2 - t1)
        elif k == "05": res = "PASS（点 Continue 后 %s 秒结果文件落盘）" % G["c5"]
        elif k == "07": res = "PASS（输出里「注意」%d 行；预设页带「Set as new task default」的卡片 %d 张）" % (G["foot_note"], int(G["r1"]))
        elif k == "10": res = "PASS（%s 项通过）" % G["fi"]
        elif k == "11": res = "PASS（%s；clone 来源：本地检出；克隆到的提交 %s）" % (
            re.sub(r"（不含下载 AppImage；含测试员看界面的几秒）", "", G["w_times"]).replace("TIMES ", "", 1), G["head"])
        elif k == "12": res = "PASS × %d（这一遍合计 %s 秒，其中主路径 %s 秒；clone %s 秒；克隆到的提交 %s；从开始到结束 %s 秒）" % (
            nx, G["d_run"], G["d_main"], G["d_clone_s"], G["head"], G["d_from"])
        else: res = "rc=%s（期望 %s）%s" % (rc, exp, verdict)
        lines.append("| %s | %s | %d 秒 |" % (LABEL[k], res, secs))
    return rows, lines


rows4, lines4 = checklist(R4, 4)
rows5, lines5 = checklist(R5, 5)
assert [r[3] for r in rows4 if r[0].startswith("05")] == ["不一致"] and all(r[3] == "一致" for r in rows4 if not r[0].startswith("05"))
c14, c24 = R4["acc_check"]; c15, c25 = R5["acc_check"]
for c in (c14, c24, c15, c25):
    assert c.endswith("一致")
a41 = [l for l in R5["step02"] if "A4.1" in l]
assert len(a41) == 1 and a41[0].startswith("A4.1 OK: W1=done"), a41
c8 = [l for l in R4["step05"] if l.startswith("FAIL C8")]
assert len(c8) == 1 and c8[0].endswith("不可用：timeout"), c8
assert (R4["m38"], R4["mk"]) == (R5["m38"], R5["mk"]) and R4["abcd"] == R5["abcd"], (R4["m38"], R5["m38"])
n38, k38, _, s38 = R4["m38"]; ka3 = R4["ma3"][1]; assert R5["ma3"] == R4["ma3"]
KDESC = dict(x[1:] for x in R5["kc"] if len(x) == 3)
assert sorted(KDESC) == ["K%02d" % n for n in range(1, 10)] and KDESC == dict(x[1:] for x in R4["kc"] if len(x) == 3)
r33, k33, s33 = F["rv33"][0], F["rv33"][1], F["rv33"][2]
assert len(F["rv33_survived"]) == s33 and F["rv33_on_N"][1] + F["rv33_on_N"][3] == r33 and F["rv33_on_N"][2] == 0 and F["rv_redo"] == [2, 2, 0, 0]

# ================= 这一页（README） =================
rep(RP, "返修之后变异、全量、20 单元和清单都在 `fa85326b` 的干净检出上又跑了一遍，见各节的「返修之后」。",
    "返修之后变异、全量、20 单元和清单都在 `fa85326b` 的干净检出上又跑了一遍，见各节的「返修之后」。返修之后另请的一位只读审查者复核了返修和整个 PR：通过，必改 1 条、不阻塞 10 条，都处置了（提交 `%s`）。"
    "处置之后那一遍清单第 5 步不过，查出是第 2 步的判据停引擎太早、留下的状态在第 5 步被撞上（K-081，不是这次改动引入的，也不是崩溃恢复的问题）；"
    "改了判据（提交 `%s`）之后整套重来：变异、全量和清单都在 `%s` 的干净检出上跑过，清单 14 步全部和期望一致，见各节的「只读复核之后」。" % (L8, N8, N8))
rep(RP, "开场判据一处） |", "开场判据一处，只读复核之后两个：处置一个，第 4 遍清单第 5 步不过之后改判据一个） |")
rep(RP, "在 /tmp/bot-wt/r38k（`fa85326b`）上，同样 |",
    "在 /tmp/bot-wt/r38k（`fa85326b`）上，同样；只读复核之后的变异、全量和清单，第四遍在 /tmp/bot-wt/r38l（`%s`）上，"
    "改判据之后的第五遍在 /tmp/bot-wt/r38n（`%s`）上，同样（20 单元没有重跑，它的脚本没动） |" % (L8, N8))
rep(RP, "判据用不着）。key 只进环境变量", "判据用不着）；只读复核之后：`patches/rerun-4.sh`、`patches/rerun-5.sh`（第四遍、第五遍：变异三批、全量、清单；20 单元不重跑）。key 只进环境变量")
rep(RP, "清单到 13:36:40；20 单元到 13:46:43 |",
    "清单到 13:36:40；20 单元到 13:46:43。只读复核 13:55–14:40；处置提交 `%s`（14:48）；第四遍 %s 起跑：变异到 %s、开场判据的变异到 %s、复核那几处的变异到 %s；全量到 %s；清单到 %s（第 5 步不过）；"
    "改判据 `%s`（15:45）；第五遍 %s 起跑：变异到 %s、开场判据的变异到 %s、复核那几处的变异到 %s；全量到 %s；清单到 %s |" % (
        L8, R4["t0"], tt(R4, "mut"), tt(R4, "a3"), tt(R4, "k"), tt(R4, "full"), tt(R4, "acc"),
        N8, R5["t0"], tt(R5, "mut"), tt(R5, "a3"), tt(R5, "k"), tt(R5, "full"), tt(R5, "acc")))
rep(RP, "第二批（第三遍）的数都在这个提交的干净检出上 |\n",
    "第二批（第三遍）的数都在这个提交的干净检出上 |\n"
    "| `%s` | 14:48:30 | 只读复核之后（通过，必改 1 条、不阻塞 10 条）：`scripts/lib/clone-source.sh` 的 scp 写法后面带着 ? 或 # 时也不写地址；验收清单结尾的核对读得到走查的不通过行、读不到被测的提交时不说一致；测试多 5 条（`clone_source_test.py` 25 → 29、`fresh_boot_evidence_test.py` 66 → 67），pytest 行 426 → 431。第四遍（清单第 5 步不过）的数在这个提交的干净检出上 |\n"
    "| `%s` | 15:45:30 | 第四遍第 5 步不过之后改判据（K-081）：`fresh-boot.sh` 停引擎之前等 worker 接的第一件委派做完（A4.1）；`fresh_boot_evidence.py` 多 `--work-status`；探针 `newpart-idle` 超时带最后一次返回；测试多 11 条，pytest 行 431 → 442。第五遍的数在这个提交的干净检出上 |\n" % (L8, N8))
rep(RP, "人之前只有一条没有文字的 assistant 消息不算开过场 |\n",
    "人之前只有一条没有文字的 assistant 消息不算开过场 |\n"
    "| m15-wait-window-2026-12-09/scripts/`accept.sh`（只读复核之后改的，`%s`） | 结尾的核对：读得到走查的不通过行（`RESULT: FAIL (3) on DS-Bot …`）才算读到；读不到被测的提交（这里不是 git 检出）时打一行「注意」，不说一致 |\n"
    "| scripts/lib/`clone-source.sh`（同上） | `clone_kind`：scp 的写法后面带着 ? 或 # 的也不写（以前只管 http 那几种） |\n"
    "| scripts/tests/`clone_source_test.py`（25 → 29 条，同上） | 多 4 条：演示脚本的结论行不写地址（静态断言）；走查不过的那一行也读得到；克隆到的提交缩写更长也认成同一个；读不到被测的提交不说一致。复核说「测试没钉住」的库和清单那几处（`git@` 那一支、同一个地址里多一个用户名、原样那支不能少 `ssh://`、缩写比较的两个方向、最后一行不能少 `FAIL_N` 的条件）用例补齐，见「只读复核之后的变异」 |\n"
    "| scripts/tests/`fresh_boot_evidence_test.py`（66 → 67 条，同上） | 多 1 条：人之前 Chief 说过一句不带人格字样的话、人在前、带人格字样的回答在后，是 PASS（复核第 9 条说这一处比原来松：是有意的，见「只读审查」） |\n"
    "| scripts/`fresh-boot.sh`（第四遍清单第 5 步不过之后改的，`%s`） | A4.1：标记文件出现之后、停引擎之前，等 worker 接的第一件委派（W1）离开 waiting，最多 120 秒；等不到只打一行注意，不算这一步不过 |\n"
    "| scripts/`fresh_boot_evidence.py`（同上） | 多 `--work-status <委派号>`：读 DS-Bot 的协调库，做完（done / failed / stopped）是 0，还没有是 3，读不到是 4 |\n"
    "| m3-crash-recovery-2026-12-08/scripts/`crash-probe.mjs`（同上） | `newpart-idle` 自己轮询；超时那一行带上最后一次 new-part 的返回（以前只打 timeout） |\n"
    "| scripts/tests/`fresh_boot_evidence_test.py`（67 → 74 条）、`crash_probe_test.py`（新 4 条，同上） | 读库的三种结果和库不在；脚本里等在停引擎之前、等不到不改退出码；等待那一段拿假的探针跑两遍；探针那一段切下来用 node 跑：成功、超时带最后一次返回、页面求值一直出错、旧写法不在了 |\n" % (L8, N8))
rep(RP, "修好的：A3=PASS A3-reason=judged A4-worker=PASS A4-chief=PASS |\n",
    "修好的：A3=PASS A3-reason=judged A4-worker=PASS A4-chief=PASS |\n"
    "| 只读复核之后补测试的第一版（两个测试文件，对着复核时的提交 `19465ef4`） | red-7-recheck-first-version.txt | 4 failed, 92 passed, 3 subtests passed in 2.35s（红的就是补的 4 条；钉住开场判据角上顺序的那一条对着现行判据本来就是绿的） |\n"
    "| 改完之后，四个文件 | green-8-recheck-four-files.txt | 109 passed, 7 subtests passed in 11.07s |\n"
    "| K-081 补测试的第一版（对着 `%s`：判据还没有等、探针还只打 timeout） | red-9-work-status-first-version.txt | 11 failed, 67 passed in 0.23s（fresh_boot_evidence_test 7 条、crash_probe_test 4 条） |\n"
    "| 改完之后，五个文件（连着 `fresh_boot_a10_test.py`、`wait_window_test.py`、`xvfb_reap_test.py`） | green-10-k081-five-files.txt | 178 passed in 158.25s |\n" % L8)
# 假令牌的说明：现算
FAKE = "ghp_NOTAREALSECRET0123456789@example.invalid"
have = {}
for root, _, files in os.walk(R / E):
    for f in files:
        p = Path(root) / f
        if p.suffix == ".png" or f == "SHA256SUMS":
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        if FAKE in t:
            have[str(p.relative_to(R / E))] = t.count(FAKE)
tot = sum(have.values()); others = sorted(x for x in have if x not in ("tdd/red-1b-first-version-detail.txt", "reviews/review-1-notes.md"))
assert set(have) >= {"tdd/red-1b-first-version-detail.txt", "reviews/review-1-notes.md"}, sorted(have)
rep(RP, "reviews/review-1-notes.md 里也引了 1 处（审查者的笔记，原样收进）。",
    "reviews/review-1-notes.md 里也引了 1 处（审查者的笔记，原样收进）；另外 %d 个文件里有 %s（%s）。一共 %d 处，都不是凭证。" % (
        len(others), "、".join("%d 处" % have[x] for x in others) if len(set(have[x] for x in others)) > 1 else "各 1 处", "、".join(others), tot))
KTAB = "\n".join("| %s | %s | 变红（测试不过） |" % ("K%02d" % n, KDESC["K%02d" % n]) for n in range(1, 10))
rep(RP, "| J04 | 第一锚也放松：人格字样在人之后直接算 PASS | 变红（测试不过） |\n",
    "| J04 | 第一锚也放松：人格字样在人之后直接算 PASS | 变红（测试不过） |\n\n"
    "只读复核之后又跑了两遍（第四遍 `%s`、第五遍 `%s`），%d 项都变红；基线第四遍 %s、第五遍 %s（第五遍多 7 条 K-081 的测试）；mutations/on-%s-mut-a3.txt、on-%s-mut-a3.txt；抬头的提交号现在从 git 读（复核第 7 条）。第五遍的驱动里这一段第一次 rc=1：变异脚本只拷了判据和它的测试两个文件，新加的测试要读 `scripts/fresh-boot.sh`，基线就挂了（幻觉日志 H-202）；脚本补上这一个文件之后，在同一个提交的另一个干净检出 /tmp/bot-wt/r38k 上重跑（rerun-5b-driver.out），入库的是重跑的那一份。\n\n"
    "### 只读复核之后的变异（第四遍在 `%s` 的干净检出 /tmp/bot-wt/r38l 上、第五遍在 `%s` 的干净检出 /tmp/bot-wt/r38n 上；`patches/rerun-4.sh`、`patches/rerun-5.sh` 先原样跑上面三批，再跑 `patches/mutate-r38c.py`）\n\n"
    "四批原样重跑，两遍的数相同、也和第三遍相同：共 %d 项，变红 %d 项，存活 0 项，跳过 %d 项（mutations/on-%s-mut-r38b.txt、on-%s-mut-r38b.txt）。复核第 10 条说的 D01、E01 两遍红的条数差 1：那两项数的是全机器的引擎，和当时机器上有没有别人的引擎有关，不是写法的问题。\n\n"
    "复核说「测试没钉住」的几处，补了测试之后每处改一下都变红（`patches/mutate-r38c.py`，9 项，两遍都变红；基线第四遍 %s、第五遍 %s）：\n\n"
    "| 编号 | 改了什么 | 结果 |\n|---|---|---|\n%s\n\n"
    "复核者自己写的 33 项（reviews/recheck-1-mut-mine.py）：它在 `19465ef4` 上跑是变红 %d、存活 %d（%s）；作者在 `%s` 的干净检出上原样重跑是变红 %d、存活 0、跳过 %d（%s；这两项的锚点被提交 `%s` 改掉了那一行），照原来的意思对着现在的写法重做，%d 项都变红（reviews/recheck-1-mut-mine-on-%s.txt、recheck-1-mut-mine-redo-on-%s.txt）。它原样重跑作者的 87 项，数逐行一致（reviews/recheck-1-mut-r38b-mine.txt：变红 %d、存活 %d、跳过 %d）。\n" % (
        L8, N8, R4["ma3"][0], R4["a3_base"], R5["a3_base"], L8, N8, L8, N8, n38, k38, s38, L8, N8, R4["k_base"], R5["k_base"], KTAB,
        k33, s33, "、".join(F["rv33_survived"]), N8, F["rv33_on_N"][1], F["rv33_on_N"][3], "、".join(F["rv33_on_N_skipped"]), L8, F["rv_redo"][1], N8, N8, F["rv87"][1], F["rv87"][2], F["rv87"][3]))
rep(RP, "\n\n## 重跑（都是作者做的）\n",
    "\n\n`%s` 的干净检出上：%s；%s（mutations/on-%s-pytest.txt、on-%s-model-check.txt）。比返修之后多 5 条：`clone_source_test.py` 25 → 29 条、`fresh_boot_evidence_test.py` 66 → 67 条。\n\n"
    "`%s` 的干净检出上：%s；%s（mutations/on-%s-pytest.txt、on-%s-model-check.txt）。比 `%s` 多 11 条：`fresh_boot_evidence_test.py` 67 → 74 条、新的 `crash_probe_test.py` 4 条。\n\n## 重跑（都是作者做的）\n" % (
        L8, R4["pytest"], R4["mc"], L8, L8, N8, R5["pytest"], R5["mc"], N8, N8, L8))

SEC4 = (
    "### 只读复核之后的入库的验收清单：第四遍（%s；第 5 步不过）\n\n"
    "汇总头：`repo: %s`、dirty %s；`%s（…）`。和期望一致的步骤 %d、不一致的步骤 %d，accept 自己的 rc=%d（外层包装 `accept-run.sh` 的退出码是 0——驱动里「清单那一段 rc=0」记的是它，幻觉日志 H-200）；%s。%s 到 %s。\n\n"
    "| 步 | 结果 | 用时 |\n|---|---|---|\n%s\n\n"
    "第 2 步这一遍的输出里有 `A4-marker OK` 之后紧跟 `boot-check exit: 0`——那时判据在标记文件一出现就停引擎（下面 K-081）。\n\n" % (
        L8, L8, R4["acc_dirty"], R4["acc_clone"], R4["acc_same"], R4["acc_diff"], R4["accept_rc"], R4["acc_end"], tt(R4, "full"), tt(R4, "acc"), "\n".join(lines4)))
A41 = a41[0]
SEC5 = (
    "### 第五遍（%s；K-081 的判据修正之后整套重来；没有设 `ACCEPT_CLONE_URL`，第 11、12 步走默认：clone 这个检出）\n\n"
    "汇总头：`repo: %s`、dirty %s；`%s（…）`。和期望一致的步骤 %d、不一致的步骤 %d，accept 自己的 rc=%d；%s。%s 到 %s。第 2 步这一遍多了一行「%s」。\n\n"
    "| 步 | 结果 | 用时 |\n|---|---|---|\n%s\n\n" % (
        N8, N8, R5["acc_dirty"], R5["acc_clone"], R5["acc_same"], R5["acc_diff"], R5["accept_rc"], R5["acc_end"], tt(R5, "full"), tt(R5, "acc"), A41, "\n".join(lines5)))
K081 = """### 第四遍第 5 步不过的原因（K-081；产品代码没动）

C8 这一项看的是「Chief 空下来以后 new-part 可用」。第四遍里 Chief 回完探针的问题（15:18:44.56–15:18:54.74，10 秒）之后 60 秒内没有再跑过任何一轮，new-part 每次都被拒；探针那时只打 timeout，不带被拒的原文。作者读这一遍的协调库（`.ds-bot/bot/coordination.sqlite`）和 Chief、worker 两个会话的会话文件，和第 3 遍（过）逐项对照（k081-diag/）：

- worker 接的第一件委派 W1 停在 waiting（第 3 遍是 done）。第 2 步里，worker 在问候那一轮用 `ask_user` 提了「Where should I start?」（15:13:35；卡留在界面上，没人回答）；W1 的那一轮（第 2 轮）写完文件 0.3 秒后就被第 2 步停引擎切断，重启后的第 3 轮读完文件又被切断；之后到第 5 步它都没有再被续跑。
- Chief 的前台工作因此留着一个打开的必需等待（等 W1 的回话），W1 上还有一个没回答的提问。DS-Bot 0.4.7 的手动 New part 在「还有活动」时拒绝，这一支把「这件 Bot 名下没做完的委派有打开的必需等待」也算作活动（`node_modules/ds-bot/src/host/parts.js` 2064–2073、6455–6456，引文在 k081-diag/refusal-code.txt），提示语和「正在跑一轮」是同一句 `Wait for the current turn to finish before starting a new part`。

所以不是崩溃恢复的问题，也不是这次改动引入的（提交 `%s` 没碰产品代码和第 2、5 步的判据），是第 2 步的判据在标记文件出现后立刻停引擎、留下的状态在第 5 步被撞上。worker 的问候词本来就要它「问一句从哪儿开始」，用不用 `ask_user` 卡看模型：第 3 遍没用（那一遍 W1 被切断之后，在下一次启动时续跑完，13:21:22 了结），这一遍用了。

**改的（提交 `%s`；先红后绿 11 failed, 67 passed → 178 passed）：**

| 文件 | 改了什么 |
|---|---|
| scripts/`fresh-boot.sh` | A4.1：标记文件出现之后、停引擎之前，等 W1 离开 waiting（最多 120 秒）；等不到只打一行注意，不算这一步不过（这一步判的是启动） |
| scripts/`fresh_boot_evidence.py` | 多 `--work-status <委派号>`：只读打开协调库；做完（done / failed / stopped）是 0，还没有是 3，读不到是 4。对着第 3 遍、第 4 遍两套试验目录现读：第 3 遍 `W1=done`、第 4 遍 `W1=waiting` |
| m3-crash-recovery-2026-12-08/scripts/`crash-probe.mjs` | `newpart-idle` 自己轮询（3 秒一次）；超时那一行带上最后一次 new-part 的返回 |
| 测试 | `fresh_boot_evidence_test.py` 多 7 条（读库的三种结果、库不在、脚本里等在停引擎之前、等待那一段拿假的探针跑两遍）；`crash_probe_test.py` 新 4 条（把探针那一段切下来用 node 跑） |

**没修的（K-081，基座行为，记进已知缺陷清单第二节）：** worker 提了问、没人回答，应用又在它干活中途被关掉，这件委派会一直停在 waiting，下一次启动也不续跑；这时 Chief 手动 New part 一直被拒，提示语说的是「等当前这一轮结束」。正常使用里 worker 做完 W1 回了话就没事；要在它做到一半时关掉应用（或崩溃）才会留下这个状态。

""" % (L8, N8)
K075 = (
    "### 第五遍 K-075 的证据（清单自己核对的两行，和第 11、12 步输出里带 clone 的行）\n\n"
    "> %s\n> %s\n> %s\n>   OK   W1a git clone 成功（%s 秒）\n> %s\n> %s\n>   OK   clone 好了（%s 秒；提交 %s）\n> %s\n\n"
    "第四遍那两行也是一致的（`%s`；`%s`）。入库脚本（patches/mk26c.py）查过：第四遍、第五遍走查、演示的输出和清单自己的汇总里，被测检出的路径（/tmp/bot-wt/r38l、/tmp/bot-wt/r38n）出现在 %d + %d 个文件里（查的范围和返修那一遍相同）。\n\n" % (
        c15, c25, R5["w_mark"], R5["w_clone_s"], R5["w_result"], R5["d_clone"], R5["d_clone_s"], R5["d_sha"], R5["d_result"],
        c14.replace("；一致", ""), c24.replace("；一致", ""), len(R4["leak_files"]), len(R5["leak_files"])))
rep(RP, "\n## 截图\n", "\n" + SEC4 + K081 + SEC5 + K075 + "## 截图\n")
SHOTS = [
    ("rerun-accept-5/clean-install-walk/shots/03-chief-opening.png", "新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），4:22 PM 的开场白「Hi! I'm Chief — I'll run your Bot team from here: routing work, creating specialists when you need them, and reporting back. … What would you like the team to help with first?」（这一遍的开场里没有人格字样，A3 靠第二锚判的），输入框 Message Chief"),
    ("rerun-accept-5/demo/run-1/main-path/shots/04-result.png", "群「You, Chief, Recorder-A」，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「我来快速核验一下文件确实存在，然后向群里确认结果。」和「已核验完成。文件名：classroom-A.txt…内容：仅一行 HIVEBOT-A-OK，我亲自读取确认无误。Recorder-A 完成得又快又准，任务关闭。」（4:24 PM）"),
    ("rerun-accept-5/shots/foot/02-plugins.png", "Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着"),
]
anchor = "- rerun-accept-2/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着。\n"
rep(RP, anchor, anchor + "\n第四遍又收了 %d 张（rerun-accept-4/），第五遍收了 %d 张（rerun-accept-5/），构成相同。第四遍的作者没有逐张打开看（那一遍的第 5 步不过，结论不靠截图）。第五遍的作者打开看过 3 张（同上三处）：\n\n%s\n" % (
    R4["png"], R5["png"], "".join("- %s：%s\n" % s for s in SHOTS)))
VERDICT = "复核的结论是通过，必改 1 条（六处占位没填，已补）、不阻塞 10 条（都处置了，提交 `%s`；见 `work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md`「只读审查」）" % L8
rep(RP, "**复核（返修之后另请的一位只读审查者，看返修和整个 PR）。** @@RECHECK@@",
    "**复核（返修之后另请的一位只读审查者，看返修和整个 PR）。** 它是只读子代理 `review-r38b`（任务书在 patches/recheck-prompt.md，是实际发出去的那一份），13:55–14:40 在游离检出 /tmp/bot-wt/r38-review2（头 `19465ef4`）上做，结论在 reviews/recheck-1.md。**结论：通过；必改 1 条、不阻塞 10 条。**\n\n"
    "必改的一条：六处占位没填——这一页、ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、work/LOG.md 和入库的任务书里，复核的结论当时还留着占位。这一批文档提交补上。\n\n"
    "| 不阻塞的十条 | 怎么处置（提交 `%s`；先红后绿：补的测试对着复核时的脚本是 4 failed, 92 passed, 3 subtests passed in 2.35s，改完四个文件 109 passed, 7 subtests passed in 11.07s） |\n|---|---|\n"
    "| 1 清单结尾的核对只认 `RESULT: PASS … on DS-Bot`，走查不过的那一行读不到，写成「没读到」；读不到被测的提交时后半的比较恒真 | 模式改成读得到不通过的那一行；读不到被测的提交时打一行「注意」、不说一致。各补一条测试 |\n"
    "| 2 scp 写法带 ? 或 # 时地址原样写，和「后面带着 ? 或 # 的也不写」不一致 | `clone_kind` 加一支；补 2 种地址的用例 |\n"
    "| 3 测试没钉住六处（`git@` 那一支放宽成 `*@*`；同一个地址里多一个 `deploy@`；原样那支少了 `ssh://`；演示脚本的结论行写地址；缩写的比较只留一个方向；最后一行去掉 `FAIL_N` 的条件） | 用例和断言补齐；每处改一下都变红（下面「只读复核之后的变异」的 K02 到 K07） |\n"
    "| 4 PLAN 写「第 38 轮仍 77 条」，实际 79 条（最大编号 K-080） | 改了（之后又记了 K-081，是 80 条） |\n"
    "| 5 这一页的文件数写 260/261，实际 263/262 | 改成最后现算 |\n"
    "| 6 假令牌的说明不全：说 5 处，patches/ 里还有 3 处 | 说明改成现算的清单 |\n"
    "| 7 on-fa85326b-mut-a3.txt 的抬头写死了上一个提交号 | 脚本改成从 git 读；换成本遍的那一份 |\n"
    "| 8 第一位审查者笔记里「合并后用公开地址另跑」在 PLAN 里没有对应的未勾项 | PLAN 加了一条未勾项 |\n"
    "| 9 开场判据角上的顺序比原来松：人之前 Chief 说过一句不带人格字样的话、人在前、带人格字样的回答在后——旧 FAIL，新 PASS | 是有意的（第二锚的本意：先于人开过场就不算迟到）；拿一条测试钉成 PASS |\n"
    "| 10 两遍变异记录里 D01、E01 红的条数差 1 | 那两项数的是全机器的引擎，和机器上有没有别人的引擎有关，见「只读复核之后的变异」 |\n\n"
    "它自己做的：基线 136 passed、model_check 15/0；`clone_kind` 试了 33 种地址；取不到库时走查 rc=2、清单 rc=2、演示 ABORTED rc=4；作者的 87 项变异原样重跑，逐行一致；自己写了 33 项变异（reviews/recheck-1-mut-mine.py），存活 6 项（%s），都是第 3 条说的那几处，补测试之后在 `%s` 上都变红；各文档的数逐个对上；新增的 9624 行扫过凭证；截图看了 4 张。它的探针输出在 reviews/recheck-1-probes/。它没核的：全量、wait_window_test、20 单元和清单的重跑、其余 44 张截图。\n\n"
    "处置之后变异、全量和清单在 `%s` 的干净检出上重跑：变异和全量都过了，清单第 5 步不过（上面 K-081）；改判据（`%s`）之后整套重来，数见各节的「只读复核之后」。" % (
        L8, "、".join(F["rv33_survived"]), N8, L8, N8))

anchor = "- 重跑都是作者做的，不是审查者做的；复核（返修之后请的那一位）也是只读、不重跑。\n"
rep(RP, anchor, anchor +
    "- 只读复核之后的提交 `%s`、`%s` 上没有重跑 20 单元：改的是清单结尾的核对、clone 地址的说法、第 2 步的判据和测试，20 单元的脚本没动。\n"
    "- 复核第 9 条（开场判据角上的顺序比原来松）没有改回去：按第二锚的本意，先于人开过场就不算迟到；拿一条测试钉成有意的 PASS。\n"
    "- K-081 是基座行为，没有修（也不该在插件里修）：worker 的提问没人回答、应用又在它干活中途被关掉，Chief 的 New part 会被那句「等当前这一轮结束」一直拒着。\n"
    "- 清单结尾的核对读不到被测的提交时的那一行「注意」、第 2 步 A4.1「等不到」的那一行注意，都只有测试守着；入库的几遍里前一种没出现过，后一种第五遍没有出现（等到的是 `%s`）。\n"
    "- 第四遍的截图（%d 张）作者没有逐张打开看；那一遍的第 5 步不过，结论不靠截图。\n" % (L8, N8, A41, R4["png"]))

anchor = "| rerun-accept-2/、rerun-soak-2/ | 返修之后那一遍（fa85326b）：构成和 rerun-accept/、rerun-soak/ 相同 |\n"
rep(RP, anchor, anchor +
    "| rerun-accept-4/ | 只读复核之后那一遍（%s）：构成和 rerun-accept-2/ 相同（没有 20 单元）；第 5 步不过 |\n"
    "| rerun-accept-5/ | 改判据之后那一遍（%s）：构成相同；14 步都和期望一致 |\n"
    "| rerun-4-driver.out、rerun-5-driver.out、rerun-5b-driver.out | 第四遍、第五遍总驱动的输出（patches/rerun-4.sh、rerun-5.sh：变异三批、全量、清单的退出码和时刻；第四遍那份里「清单那一段 rc=0」是外层包装的退出码，accept 自己的 rc 在 rerun-accept-4/accept.driver 末行；第五遍那份里开场判据那一段第一次 rc=1，rerun-5b-driver.out 是重跑的记录） |\n"
    "| k081-diag/ | 第四遍第 5 步不过的诊断材料（脚本是 patches/mk-k081-diag.py）：coordination-works-and-waits.txt（第 3 遍、第 4 遍协调库里的委派和等待）、chief-session-window.txt、worker-session-window.txt（出问题那几分钟里两个会话的事件）、refusal-code.txt（DS-Bot 0.4.7 里拒掉 New part 的那几行） |\n"
    "| tdd/（第四批） | red-7-recheck-first-version.txt、green-8-recheck-four-files.txt、red-9-work-status-first-version.txt、green-10-k081-five-files.txt |\n"
    "| mutations/（只读复核之后，第四遍和第五遍） | on-%s-mut-r38b.txt、on-%s-mut-r38b.txt（四批，共 87 项），on-%s-mut-a3.txt、on-%s-mut-a3.txt（各 4 项），on-%s-mut-r38c.txt、on-%s-mut-r38c.txt（复核指出的 9 处，各 9 项），on-%s-pytest.txt、on-%s-pytest.txt、on-%s-model-check.txt、on-%s-model-check.txt |\n" % (
        L8, N8, L8, N8, L8, N8, L8, N8, L8, N8, L8, N8))
rep(RP, "| mutations/（开场判据） | on-fa85326b-mut-a3.txt（4 项，都变红） |\n", "")
rep(RP, "recheck-prompt.md（复核的任务书） |\n",
    "recheck-prompt.md（复核的任务书，后来换成实际发出去的那一份） |\n"
    "| patches/（第四批） | rerun-4.sh、rerun-5.sh（总驱动）、mutate-r38c.py（复核指出的 9 处的变异）、mutate-r38b.py 和 mutate-a3.py（现在的版本：后者的抬头从 git 读提交号）、mk26c.py（入库）、mk26facts-c.py（取数）、docs-r38d.py（这一页和其它文档的补丁）、recheck-prompt-final.md（实际发出的任务书）；提交说明 msg-l、msg-n.txt，sha-l、sha-n.txt |\n"
    "| patches/（K-081） | fix-k081.py、fix-k081b.py（改判据和探针的补丁）、add-work-status-tests.py（先写的那 7 条测试）、mk-k081-diag.py（诊断材料）、acc-442.py（ACCEPTANCE 的 pytest 行） |\n")
rep(RP, "README.md（作者的说明）；复核的记录有了才收 |",
    "README.md（作者的说明）；复核的记录：recheck-1.md（结论）、recheck-1-mut-mine.py 和它的三份输出（recheck-1-mut-mine.txt 是它在 `19465ef4` 上跑自己的 33 项，recheck-1-mut-mine-on-%s.txt 是作者在 `%s` 上原样重跑的，recheck-1-mut-mine-redo-on-c246752e.txt 是跳过的两项照原意重做的，recheck-1-mut-r38b-mine.txt 是它重跑作者 87 项的）、recheck-1-probes/（它的探针输出 8 个） |" % (N8, N8))
rep(RP, "bash patches/rerun-3.sh /path/to/clean-checkout\n",
    "bash patches/rerun-3.sh /path/to/clean-checkout\n"
    "# 只读复核之后（第四批）：复核指出的 9 处的变异（有存活或跳过就退出 1，输出打在屏幕上）；总驱动（变异三批、全量、清单）\n"
    "python3 patches/mutate-r38c.py /path/to/clean-checkout\n"
    "bash patches/rerun-4.sh /path/to/clean-checkout     # 第四遍，提交 b9abbf4e\n"
    "bash patches/rerun-5.sh /path/to/clean-checkout     # 第五遍，提交 c246752e\n"
    "# K-081 的诊断材料（读第 4 遍那套试验目录里的协调库和会话文件）\n"
    "python3 patches/mk-k081-diag.py\n")
# ================= 其它文档 =================
M26 = "`work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
rep(KI, "返修时新增 K-079；重跑清单时又修掉 K-080），基座 DS-Bot 0.4.7",
    "返修时新增 K-079；重跑清单时又修掉 K-080；只读复核之后、第四遍清单第 5 步不过之后新增 K-081），基座 DS-Bot 0.4.7")
rep(KI, "走查、演示和清单的输出里没有被测检出的路径（%s`） |" % M26,
    "走查、演示和清单的输出里没有被测检出的路径（%s`）；只读复核之后（`%s`）又补了核对的两处（走查不过的行也读得到；读不到被测的提交时不说一致）和 scp 写法的地址说法。"
    "整遍清单又跑了两遍：第四遍 13 步一致、1 步不一致（第 5 步，是 K-081，和这一条无关），改判据之后第五遍（`%s`）和期望一致的步骤 %d、不一致的步骤 %d，两步克隆到的提交就是 `%s`（同页 rerun-accept-4/、rerun-accept-5/） |" % (M26, L8, N8, R5["acc_same"], R5["acc_diff"], N8))
rep(KI, "不一致的步骤 0（%s`/rerun-accept-2/） |" % M26,
    "不一致的步骤 0（%s`/rerun-accept-2/）；复核指出角上的顺序比原来松，是有意的，拿一条测试钉住（`%s`） |" % (M26, L8))
s = read(KI); head = s[:s.index("\n## 三、已经修掉的（留档）")].rstrip()
last = head[head.rfind("\n| K-") + 1:]
assert last.startswith("| K-") and last.count(" | ") >= 2, last[:80]
rep(KI, last, last + "\n" + (
    "| K-081 | worker 用 `ask_user` 提的问没人回答、应用又在它干活中途被关掉（或崩溃）时，这件委派会一直停在 `waiting`，下一次启动也不续跑（有没回答的提问就不自动续跑）；"
    "这时 Chief 手动 New part 一直被拒，提示语和「正在跑一轮」是同一句 `Wait for the current turn to finish before starting a new part`——DS-Bot 0.4.7 把「这件 Bot 名下没做完的委派有打开的必需等待」也算作还有活动"
    "（`node_modules/ds-bot/src/host/parts.js` 2064–2073、6455–6456）。正常使用里 worker 做完回了话就没事。演示和验收：第 2 步的判据以前在标记文件出现后就停引擎，会留下这个状态（第 38 轮第 4 遍入库的验收清单第 5 步因此不过）；"
    "现在停引擎之前等第一件委派做完（`scripts/fresh-boot.sh` 的 A4.1，`c246752e`） | 第 38 轮只读复核之后、第 4 遍清单第 5 步不过时记（2026-12-11）：诊断材料 %s/k081-diag/`"
    "（协调库两遍的对照、两个会话的事件、DS-Bot 里拒掉的那几行）；证据页的「第四遍第 5 步不过的原因（K-081）」 |" % (M26 + "/k081-diag/")))
rep(KI, "@@KI_RECHECK@@。重跑本身是作者做的。",
    VERDICT + "。第四遍清单第 5 步不过（K-081）是第 2 步判据留下的状态，不是这次改动引入的；改判据之后第五遍和期望一致的步骤 %d、不一致的步骤 %d（同页 rerun-accept-4/、rerun-accept-5/）。重跑本身是作者做的。" % (R5["acc_same"], R5["acc_diff"]))
rep(AC, "（@@AC_RECHECK@@）", "（" + VERDICT + "）")
rep(AC, "（前一遍在 rerun-accept-2-prev/） |",
    "（前一遍在 rerun-accept-2-prev/）；只读复核之后在 `%s` 上又跑了一遍：13 步一致、1 步不一致（第 5 步；K-081，第 2 步判据留下的状态，rerun-accept-4/）；"
    "改判据之后在 `%s` 上第五遍：和期望一致的步骤 %d、不一致的步骤 %d，清单自己核对的两行「%s」「%s」，第 11 步 clone %s 秒、第 12 步 %s 秒（clone 来源：本地检出）；证据 `m26-clone-source-2026-12-11/rerun-accept-5/` |" % (
        L8, N8, R5["acc_same"], R5["acc_diff"], c15, c25, R5["w_clone_s"], R5["d_clone_s"]))
rep(RN, "人先说话、开场迟到的仍然算不过（K-080）。\n",
    "人先说话、开场迟到的仍然算不过（K-080）。\n"
    "  - 只读复核之后又改：验收清单结尾的核对读得到走查的不通过那一行，读不到被测的提交时打一行注意、不说一致；scp 写法的 clone 地址后面带着 ? 或 # 时也不写进输出。\n"
    "  - 只读复核之后重跑清单，第 5 步不过，查出是第 2 步的判据在标记文件出现后就停引擎、留下的状态在第 5 步被撞上（K-081，基座行为，记着没修）：现在停引擎之前先等 worker 接的第一件委派做完；探针 newpart-idle 超时那一行带上最后一次返回。产品代码没动。\n")
rep(RN, "全量 426 条全过（`fa85326b`）。",
    "全量 426 条全过（`fa85326b`）。只读复核之后测试 431 条（clone 地址的说法和清单的核对补 4 条、开场判据钉住 1 条）；复核者自己写的 33 项变异在 `19465ef4` 上存活 6 项，补测试之后全部变红；"
    "K-081 的判据改动再补 11 条，是 442 条，全量 442 条全过（`%s`）。" % N8)
rep(RN, "清单自己核对第 11、12 步克隆到的提交就是 `fa85326b`。",
    "清单自己核对第 11、12 步克隆到的提交就是 `fa85326b`。只读复核之后在 `%s` 上清单又跑了一遍：13 步一致、1 步不一致（第 5 步；K-081），改判据之后在 `%s` 上第五遍：和期望一致的步骤 %d、不一致的步骤 %d，克隆到的提交就是 `%s`（20 单元没有重跑，它的脚本没动）。" % (
        L8, N8, R5["acc_same"], R5["acc_diff"], N8))
rep(RN, "返修和重跑时又新增四条（H-196 到 H-199，共 199 条）。",
    "返修和重跑时又新增四条（H-196 到 H-199），只读复核之后又新增三条（H-200 到 H-202，共 202 条）。")
rep(RN, "@@RN_RECHECK@@", VERDICT + "。")
rep(RN, "清单里别的全机器口径的读数没动；合并后的回测另记。", "清单里别的全机器口径的读数没动；K-081 是基座行为，没修；合并后的回测另记。")
rep(PL, "第 38 轮仍 77 条：K-075、K-078 转已修，随每轮更新） |",
    "第 38 轮 80 条（最大编号是 K-081）：K-075、K-078 转已修，新增 K-079（未修）、K-080（当天修了）和 K-081（归 DS-Bot 的行为，记着没修），随每轮更新） |")
rep(PL, "按新写法重做进了新批（%s`「返修」）。" % M26,
    "按新写法重做进了新批（%s`「返修」）。只读复核之后（`%s`）又补了核对的两处和 scp 写法的地址说法；整遍清单第四遍 13 步一致、1 步不一致（第 5 步，是 K-081），改判据之后第五遍（`%s`）和期望一致的步骤 %d、不一致的步骤 %d（同页 rerun-accept-4/、rerun-accept-5/）。" % (
        M26, L8, N8, R5["acc_same"], R5["acc_diff"]))
rep(PL, "不一致的步骤 0（%s`/rerun-accept-2/）。" % M26,
    "不一致的步骤 0（%s`/rerun-accept-2/）。复核指出角上的顺序比原来松，是有意的，拿一条测试钉住（`%s`）。" % (M26, L8))
k080 = "复核指出角上的顺序比原来松，是有意的，拿一条测试钉住（`%s`）。\n" % L8      # 先改 K-080 那一行，再把两条新的接在它后面
rep(PL, k080, k080 +
    "- [x] K-081（第 38 轮只读复核之后、第 4 遍清单第 5 步不过时记，归 DS-Bot 的行为，没修；判据当天改掉，PR #70，`c246752e`）：worker 用 ask_user 提的问没人回答、应用又在它干活中途被关掉，这件委派一直停在 waiting，下一次启动不续跑，"
    "Chief 手动 New part 被拒（提示语是「等当前这一轮结束」）。第 2 步的判据以前在标记文件出现后就停引擎，会留下这个状态；现在等 W1 做完再停（A4.1），探针 newpart-idle 超时带最后一次返回；测试多 11 条（442）。"
    "诊断材料在 %s/k081-diag/`；改判据之后第五遍清单 14 步一致（%s`/rerun-accept-5/）。\n"
    "- [ ] 合并 PR #70 之后，用公开仓库的地址把入库的验收清单另跑一遍（`ACCEPT_CLONE_URL` 指向公开仓库，第 11、12 步从公开仓库克隆；合并后回测的证据页 m27）。归我们。第一条只读审查者的笔记里提过（reviews/review-1-notes.md），复核第 8 条指出这里没有对应的未勾项。\n" % (M26, M26))
rep(LG, "@@LOG_RECHECK@@",
    "它是只读子代理 `review-r38b`，13:55–14:40 在游离检出 /tmp/bot-wt/r38-review2（头 `19465ef4`）上做，结论在 %s/reviews/recheck-1.md`。**结论：通过；必改 1 条、不阻塞 10 条。** 必改的一条是六处占位没填（把复核的结论留成了占位）。不阻塞的十条：清单的核对读不到走查的不通过行、读不到被测的提交时后半比较恒真；scp 写法带 ? 或 # 时地址原样写；测试没钉住六处；PLAN 写「仍 77 条」；证据页的文件数写错；假令牌的说明不全；一份变异记录的抬头写死提交号；「合并后用公开地址另跑」在 PLAN 里没有未勾项；开场判据角上的顺序比原来松；两遍变异记录里两项红的条数差 1。\n\n"
    "**处置（14:40–14:48，提交 `%s`）。** 先红后绿：补的测试对着复核时的脚本是 `4 failed, 92 passed, 3 subtests passed in 2.35s`，改完四个文件 `109 passed, 7 subtests passed in 11.07s`。改的：`accept.sh` 结尾的核对读得到 `RESULT: FAIL (N) …` 那一行，读不到被测的提交时打一行注意、不说一致；`scripts/lib/clone-source.sh` 的 scp 写法带 ? 或 # 时也不写地址；测试多 5 条（`clone_source_test.py` 25 → 29，`fresh_boot_evidence_test.py` 66 → 67），pytest 行 426 → 431。第 9 条（开场判据角上的顺序）是有意的，拿一条测试钉住；第 4、5、6、8 条改文档；第 7 条把脚本改成从 git 读提交号、记录换成本遍的。\n\n"
    "**第四遍（作者；`/tmp/r38-run/rerun-4.sh`，`%s` 的干净检出 /tmp/bot-wt/r38l；20 单元不重跑，它的脚本没动）。** %s 起跑：变异到 %s（四批 87 项变红 %d、存活 0、跳过 %d；开场判据 %d 项都变红；复核指出的 %d 处 %d 项都变红）；全量到 %s（`%s`；%s）；清单到 %s：**13 步一致、1 步不一致（第 5 步 C8：Chief 空下来后 new-part 还是不可用，探针只打 timeout）**。复核者的 33 项变异在 `%s` 上原样重跑，%d 项都变红（它在 `19465ef4` 上是变红 %d、存活 %d）。\n\n"
    "**第四遍第 5 步不过的原因（K-081）。** 没有直接重跑：读这一遍的协调库和 Chief、worker 的会话文件，和第 3 遍（过）逐项对照（%s/k081-diag/`）。第 2 步里 worker 在问候那一轮用 `ask_user` 提了「Where should I start?」，没人回答；标记文件一出现判据就停了引擎（两次），它做 W1 的那一轮被切断，W1 一直停在 waiting（第 3 遍是 done：那一遍没用 ask_user，W1 被切断后在下一次启动时续跑完）；"
    "下一次启动因为有没回答的提问不续跑。Chief 名下这件没做完的委派有一个打开的必需等待，DS-Bot 0.4.7 把它当作「还有活动」，手动 New part 被拒，提示语是「等当前这一轮结束」（`parts.js` 2064–2073、6455–6456）。不是崩溃恢复的问题，也不是提交 `%s` 引入的。基座行为记成 K-081，没修。\n\n"
    "**改判据（15:30–15:45，提交 `%s`；先红后绿：11 failed, 67 passed → 178 passed）。** `scripts/fresh-boot.sh` 加 A4.1：标记文件出现之后、停引擎之前等 W1 离开 waiting（最多 120 秒，等不到只打注意）；`scripts/fresh_boot_evidence.py` 多 `--work-status`（只读打开协调库；对着第 3 遍、第 4 遍两套试验目录现读是 `W1=done`、`W1=waiting`）；`crash-probe.mjs` 的 `newpart-idle` 自己轮询，超时带最后一次 new-part 的返回。测试多 11 条，pytest 行 431 → 442。\n\n"
    "**第五遍（作者；`/tmp/r38-run/rerun-5.sh`，`%s` 的干净检出 /tmp/bot-wt/r38n）。** %s 起跑：变异到 %s（数和第四遍相同）；开场判据的变异那一段第一次 rc=1（变异脚本的基线少了 scripts/fresh-boot.sh，H-202），补上之后在另一个干净检出上重跑到 %s，4 项都变红；全量到 %s（`%s`；%s）；清单到 %s：和期望一致的步骤 %d、不一致的步骤 %d，核对两行都是 `%s`；第 2 步多了一行「%s」。\n\n" % (
        M26, L8, L8, R4["t0"], tt(R4, "mut"), k38, s38, ka3, R4["mk"][0], R4["mk"][1], tt(R4, "full"), R4["pytest"], R4["mc"], tt(R4, "acc"),
        L8, F["rv33_on_N"][1], k33, s33, M26, L8, N8,
        N8, R5["t0"], tt(R5, "mut"), tt(R5, "a3"), tt(R5, "full"), R5["pytest"], R5["mc"], tt(R5, "acc"), R5["acc_same"], R5["acc_diff"], N8, A41))
# ---- AI 幻觉日志：H-200 到 H-202
H199 = [l for l in read(HL).splitlines() if l.startswith("| H-199 |")]
assert len(H199) == 1
rep(HL, H199[0] + "\n", H199[0] + "\n" +
    "| H-200 | 第 38 轮只读复核之后 | 工具误用 | 第四遍的总驱动（`rerun-4.sh`）把外层包装 `accept-run.sh` 的退出码记成「清单那一段 rc=0」；accept 自己是 rc=1（第 5 步不过） | 清单跑完读驱动输出：三段都写着 rc=0，汇总却是 13 步一致、1 步不一致；`accept.driver` 末行才是 `accept rc=1`。要是只看驱动的那一行，会把这一遍当成过了 | 读数的时候对不上（汇总和驱动不一致） | 第五遍的驱动把 accept 自己的 rc 一并记进同一行；取数脚本读 `accept.driver` 里的 `accept rc`，不读外层的 | %s/rerun-4-driver.out、rerun-accept-4/accept.driver、patches/rerun-5.sh、mk26facts-c.py |\n"
    "| H-202 | 第 38 轮只读复核之后 | 工具误用 | 给 K-081 补了 7 条要读 `scripts/fresh-boot.sh` 的测试，就起了第五遍；开场判据的变异脚本（`mutate-a3.py`）只拷判据和它的测试两个文件，基线一跑就挂（rc=1） | 驱动里这一段第一次 rc=1，白等十几秒；其余几段不受影响 | 驱动输出里 `开场判据的变异 rc=1 AssertionError` | 脚本补上这一个文件，在同一个提交的另一个干净检出上重跑，4 项都变红（rerun-5b-driver.out）；加了测试之后、起长跑之前，先把会碰到它的变异脚本单独跑一遍 | %s/rerun-5-driver.out、rerun-5b-driver.out、patches/mutate-a3.py |\n"
    "| H-201 | 第 38 轮只读复核之后 | 判据写错 | 第 2 步的判据（`scripts/fresh-boot.sh`）在标记文件一出现就停引擎，不看 worker 接的第一件委派做完没有 | 第 4 遍清单第 5 步因此不过：worker 在问候里用 `ask_user` 提了问、没人回答，被切断的 W1 一直停在 waiting，Chief 的 New part 被拒；以前十几遍没撞上，只是因为模型没用 `ask_user` 卡，或 W1 恰好被下一次启动续跑完 | 清单第 5 步 C8 不过，探针只打 timeout；读协调库和两个会话的会话文件、和第 3 遍逐项对照才定下来 | 先写测试（11 条，对着旧判据红），再改：停引擎之前等 W1 做完（A4.1，等不到只打注意）、探针超时带最后一次返回；第五遍整遍清单 14 步一致。清单哪一步红了先查原因，不重跑一遍了事 | %s/k081-diag/、rerun-accept-4/、rerun-accept-5/；KNOWN-ISSUES 的 K-081 |\n" % (M26, M26, M26))
rep(HL, "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 68 |", "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 70 |")
rep(HL, "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 70 |", "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 71 |")
v = [l for l in read(HL).splitlines() if l.startswith("> **版本行**")]
assert len(v) == 1 and "第 38 轮七条，返修四条；" in v[0], v[0][:200]
rep(HL, "第 38 轮七条，返修四条；", "第 38 轮七条，返修四条，只读复核之后三条；")
krows = [l for l in read(KI).splitlines() if re.match(r"^\| K-\d{3} \|", l)]
assert len(krows) == 79 and max(krows).startswith("| K-080 |"), (len(krows), max(krows)[:12])

# ================= 核对旧文本各出现一次，再写 =================
by = {}
for path, old, new in P:
    assert not re.search(r"@@S\d@@", old + new), old[:80]      # 截图的说明必须已经填好
    by.setdefault(path, []).append((old, new))
out = {}
for path, lst in by.items():
    t = read(path)
    for old, new in lst:
        assert t.count(old) == 1, (path, t.count(old), old[:70])
        t = t.replace(old, new)
    out[path] = t
krows = [l for l in out[KI].splitlines() if re.match(r"^\| K-\d{3} \|", l)]
assert len(krows) == 80 and max(krows).startswith("| K-081 |"), (len(krows), max(krows)[:12])
assert sum(1 for l in out[HL].splitlines() if re.match(r"^\| H-\d+ \|", l)) == 202
n = 0
for root, _, files in os.walk(R / E):
    for f in files:
        if Path(root) == R / E and f in ("README.md", "SHA256SUMS"):   # 只除去这一页和清单；reviews/README.md 是另一个文件，要数进去
            continue
        n += 1
t, k = re.subn(r"共 \d+ 个文件，另有本页和 SHA256SUMS（\d+ 行）（这一页定稿时现算的）",
               "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一页定稿时现算的；复核第 5 条：以前是在最后几个脚本入库之前写的）" % (n, n + 1), out[RP])
assert k == 1, k
out[RP] = t
left = sorted((p.split("/")[-1], x) for p, t in out.items() for x in re.findall(r"@@[A-Z_0-9]+@@", t))
assert left == [], left      # 这一批不留占位：复核者看过处置之后的结论出来之后另起一段补上
for path, t in out.items():
    if W:
        io.open(R / path, "w", encoding="utf-8", newline="").write(t)
    print("写了" if W else "将写", path, "%+d 行" % (t.count("\n") - read(path).count("\n")))
print("文件数", n)
