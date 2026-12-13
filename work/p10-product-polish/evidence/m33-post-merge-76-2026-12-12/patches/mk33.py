#!/usr/bin/env python3
"""m33（第 43 轮第一笔）的入库和这一页的 README：PR #76 的合并记录、合并后回测的输出、第 42 轮第三次复查的结论和任务书、闸和来源清单两道核对的实测。
数都从输出文件和 git 里读。reviews/ 的每个文件记 sha256 前 16 位，重出 README 时核对（H-229 之后入库脚本都这样做）。
用法：mk33.py <检出> [--write]"""
import hashlib, io, json, os, re, shutil, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96)
FENCE = BT * 3
NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/"
D = ROOT + "/" + E
R = "/tmp/r39-run/"; P = "/tmp/r42-run/postmerge76/"; Q = "/tmp/r43-run/"
MC, SH, PM = "80aeb909", "a9c0ee39", "f00298eb"      # PR #76 的合并提交、PR 的头、它之前的主线（PR #75 的合并提交）
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def rd(p): return io.open(p, encoding="utf-8").read()
SRC = [("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("driver.out", "/tmp/r42-run/postmerge76.out"), ("sums.txt", P + "sums.txt"), ("verify.stdout", P + "verify.stdout"), ("verify-r41.stdout", P + "verify-m31.stdout"),
       ("verify-r42.out", P + "verify/verify.out"), ("verify-r41.out", P + "verify-m31/verify.out"), ("pr-merge.json", P + "pr-merge.json"),
       ("gate-test.txt", Q + "gate-test/gate-test.txt"), ("gate-test-rerun.txt", Q + "gate-test/gate-test-rerun.txt"), ("src-check.txt", Q + "src-check/out.txt"),
       ("soak/soak.out", "/tmp/r42-run/soak20-out/soak.out"), ("soak/driver.out", "/tmp/r42-run/soak20-out/driver.out"),
       ("reviews/recheck42-3.md", R + "keep/recheck42-3.md"), ("reviews/recheck42-3-prompt.md", R + "keep/recheck42-3-prompt.md"),
       ("patches/mk33.py", Q + "mk33.py"), ("patches/build-43.sh", Q + "build-43.sh"), ("patches/verify-r43.sh", Q + "verify-r43.sh"),
       ("patches/gate-test.sh", Q + "gate-test.sh"), ("patches/src-check.sh", Q + "src-check.sh"),
       ("patches/docs-r43a.py", Q + "docs-r43a.py"), ("patches/msg-r43a.txt", Q + "msg-r43a.txt")]
DESC = {"mk33.py": "入库和写这一页", "build-43.sh": "入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放；闸的六条路和来源清单的变异每跑一遍都重做；提交之前先在一个一次性的干净检出里跑一遍核对脚本）",
        "verify-r43.sh": "核对文档脚本：从 80aeb909 按入库的顺序重放，五个文档要和提交里的逐字节相同",
        "gate-test.sh": "入库脚本的「提交之前先核对」那一段在六条路上的收尾，改前（2c286ca7）、改后各跑一遍（输出 gate-test.txt；默认只写自己的输出目录，带 --freeze 才拷到入库的那一份）",
        "src-check.sh": "来源清单核对的变异实跑：拿入库的 mk 脚本做一个拿掉来源清单一行的副本，干跑必须断言（输出 src-check.txt）",
        "docs-r43a.py": "第一个提交的文档脚本", "msg-r43a.txt": "第一个提交的提交说明"}
REV = {"recheck42-3.md": "第 42 轮第三次复查的结论（review-r42b，在 a9c0ee39 上）", "recheck42-3-prompt.md": "它的任务书"}
REV_SHA = {"recheck42-3.md": "353bfa514e396b1f", "recheck42-3-prompt.md": "a2a6806d5d50fe63"}
REV_SRC = {"recheck42-3.md": R + "keep/recheck42-3.md", "recheck42-3-prompt.md": R + "keep/recheck42-3-prompt.md"}
REV_MTIME = {"recheck42-3.md": "11:14:10", "recheck42-3-prompt.md": "11:03:13"}
# ---------------- 事实：合并
PRJ = json.loads(rd(P + "pr-merge.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 76 and PRJ["mergedAt"] == "2026-12-12T16:15:41Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC)
assert CT == "2026-12-13T00:15:40+08:00", CT
assert git("diff", "--stat", PM, MC, "--", "scripts", "app") == ""
# ---------------- 事实：合并后回测
PY = rd(P + "pytest.txt").rstrip(NL).split(NL)
assert PY[-1] == "pytest rc=0", PY[-1]
PT = re.search(r"(\d+ passed, \d+ subtests passed in [\d.]+s \(0:\d\d:\d\d\))", PY[-2]).group(1)
HDR = re.search(r"(\d\d:\d\d:\d\d)；负载 ([\d.]+) [\d.]+ [\d.]+$", PY[0]); START = HDR.group(1); LOAD = HDR.group(2)
assert PY[0].startswith("# 合并提交 " + MC + "（PR #76；游离检出 /tmp/bot-wt/r42pm，跑之前 git status --porcelain 为空）"), PY[0]
MK = rd(P + "model-check.txt").rstrip(NL).split(NL)
assert MK[-1] == "model_check rc=0" and MK[-2] == "pass=15 fail=0", MK[-2:]
GD = rd(P + "doc-guards.txt").rstrip(NL).split(NL)
assert GD[-1] == "guards rc=0" and GD[-2].startswith("37 passed"), GD[-2:]
GT2 = GD[-2]
DR = rd("/tmp/r42-run/postmerge76.out").rstrip(NL).split(NL)
assert DR[0] == "scripts/ app/ 相对 f00298eb 的改动：[]" and DR[-1] == "driver rc=0", (DR[0], DR[-1])
ENDM = re.search(r"检出是否干净：\[\] 负载 [\d. ]+ (\d\d:\d\d:\d\d)$", DR[-2]); END = ENDM.group(1)
S = rd(P + "sums.txt").rstrip(NL).split(NL)
assert len(S) == 8 and all(l.endswith(" rc=0") for l in S) and S[0].startswith("m1-clean-install") and S[-1].startswith("m32-post-merge-75"), S
V42 = rd(P + "verify/verify.out").rstrip(NL).split(NL)
ST = [l for l in V42 if re.match(r"^docs-r42[a-f] ", l)]
assert len(ST) == 12 and all("：rc=0；" in l for l in ST), ST
ML = [l for l in V42 if l.startswith("mk32 重出：rc=0；")][0]
M32N = re.search(r"（(\d+) 行，(\d+) 个文件）", ML)
V42S = rd(P + "verify.stdout").rstrip(NL).split(NL)      # 结论那一行（VERIFY RESULT）只打在 stdout 里，不写进 verify.out
assert V42[-1] == "检出还原干净" and "五个文档和提交里的逐字节相同" in V42 and M32N and V42S[-1] == "VERIFY RESULT: PASS", (V42[-1], V42S[-1])
V41 = rd(P + "verify-m31/verify.out").rstrip(NL).split(NL)
ST41 = [l for l in V41 if re.match(r"^docs-r41[a-d] ", l)]
assert len(ST41) == 8 and all("：rc=0；" in l for l in ST41), ST41
V41S = rd(P + "verify-m31.stdout").rstrip(NL).split(NL)
assert V41[-1] == "检出还原干净" and "五个文档和提交里的不一样" in V41 and any(l.startswith("mk31 重出：rc=0；这一页和重出来的一样") for l in V41) and V41S[-1] == "VERIFY RESULT: FAIL", (V41[-1], V41S[-1])
# ---------------- 事实：第三次复查
RECHK3 = rd(Q + "m33-recheck3.txt").strip()
R3L = rd(REV_SRC["recheck42-3.md"]).count(NL)
# ---------------- 事实：20 单元
SK = rd("/tmp/r42-run/soak20-out/soak.out").rstrip(NL).split(NL)
OKU = [l for l in SK if re.match(r"^\d\d:\d\d:\d\d 单元 \d+/20（[a-z-]+）：OK — ", l)]
assert len(OKU) == 20 and len([l for l in SK if "单元 " in l and "/20（" in l]) == 20, len(OKU)
SUMM = "fresh-boot=0 soak=0 health-check=0 no-echo=0 chief-native=0 authorship=0"
assert SK[-1].startswith("soak rc=0 ") and SK[-2] == "SOAK RESULT: PASS" and SK[-3] == SUMM, SK[-3:]      # 末行是驱动追加的「soak rc=0 时刻」
ROT = [l for l in SK if re.match(r"^\d\d:\d\d:\d\d 轮转 \d：Chief 会话 \S+ → \S+（new-part ok），插件 \d+ms 跟上", l)]
assert len(ROT) == 3, ROT
SUMML = [l for l in SK if re.search(r" 汇总：20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 [\d.]+ 秒", l)][0]
TAKEN = re.search(r"总耗时 ([\d.]+) 秒", SUMML).group(1)
ENG = [l for l in SK if l.startswith("launcher=")][0]
assert "alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）" in ENG, ENG
REF = [l for l in SK if "轮转第 1 次没成" in l]
assert len(REF) == 1 and "bot/refused" in REF[0], REF
RT = re.search(r"^(\d\d:\d\d:\d\d)", REF[0]).group(1); RT2 = re.search(r"^(\d\d:\d\d:\d\d)", ROT[1]).group(1)
assert RT < RT2 and [re.search(r"轮转 (\d)：", l).group(1) for l in ROT] == ["1", "2", "3"]      # 被拒的那一次在第 2 次轮转之前
KINDS = [re.search(r"/20（([a-z-]+)）：OK — ", l).group(1) for l in OKU]
DK = rd("/tmp/r42-run/soak20-out/driver.out").rstrip(NL).split(NL)
SKS = re.search(r"(\d\d:\d\d:\d\d)$", DK[0]).group(1); SKE = re.search(r"(\d\d:\d\d:\d\d)$", DK[1]).group(1)
assert DK[0].startswith("被测提交 " + MC + "；起跑时 Xvfb=0") and "soak 跑完 Xvfb=0" in DK[1] and len(DK) == 2, DK
# ---------------- 事实：闸的六条路、来源清单的变异
GT = [l.strip() for l in rd(Q + "gate-test/gate-test.txt").rstrip(NL).split(NL)]
GL = [l for l in GT if l.startswith(("old ", "new "))]
KEYS = ["pass", "early-exit", "missing", "sigterm", "sigint", "sigkill"]
assert [l.split("：")[0] for l in GL] == ["old " + k for k in KEYS] + ["new " + k for k in KEYS], GL
def took(l): return float(re.search(r"用时 ([\d.]+)s；", l).group(1))
for l in GL:      # 改后只有 SIGKILL 收不了；改前两条提前退出的路和三条信号路都留下；十二次暂存的树都不动
    if (l.startswith("old ") and not l.startswith("old pass")) or l.startswith("new sigkill"):
        assert "不过（rc=" in l and "worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1" in l, l
    else:
        assert "worktree 回到 1；自己登记的、收尾后还在的 worktree 0" in l, l
    assert "暂存的树前后相同" in l and took(l) < 15, l
assert "rc=143" in GL[3] and "rc=130" in GL[4] and "rc=137" in GL[5] and "rc=130" in GL[10] and "rc=137" in GL[11]
TOT = re.search(r"整遍用时 ([\d.]+)s$", GT[-1]).group(1)
NORM = lambda l: re.sub(r"verify-tmp\.[A-Za-z0-9]+", "verify-tmp.*", re.sub(r"用时 [\d.]+s", "用时 Ns", l))
GR = [l.strip() for l in rd(Q + "gate-test/gate-test-rerun.txt").rstrip(NL).split(NL)]
assert GR[-1] == "和入库的那一份（gate-test/gate-test.txt）规范化后相同" and [NORM(l) for l in GR if l.startswith(("old ", "new "))] == [NORM(l) for l in GL], GR[-1]
SC = [l.strip() for l in rd(Q + "src-check/out.txt").rstrip(NL).split(NL)]
def scl(k): return [l for l in SC if l.startswith(k)]
assert len(scl("# 变异对象 ")) == 1 and scl("没改过的干跑：")[0].startswith("没改过的干跑：rc=0；") and scl("拿掉的条目：patches/") and scl("改坏的干跑：")[0].startswith("改坏的干跑：rc=1；") and "来源清单里没有的文件" in scl("改坏的干跑：")[0] and SC[-1] == "结论：拦住了", SC
# ---------------- merge.txt
LOGCMD = 'git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 4'
MERGE = NL.join([
    "PR #76（第 42 轮第一笔）的合并记录。mk33.py 生成。前几行的时刻是机器当地时间（EST，UTC-5）；git log 那一行带着提交自己的时区（合并提交是 +08:00），换算过来才是当地时间。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "，就是当地的 11:15:40；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是 11:15:41）",
    "父提交：" + FULL[1] + "（main，PR #75 的合并提交 " + PM + "）、" + FULL[2] + "（PR #76 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "scripts/、app/ 相对 " + PM + " 的改动：没有（git diff --stat 为空）",
    FENCE,
    "$ " + LOGCMD + " " + MC,          # 写出来的命令就是下面真跑的那一条
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "4", MC),
    FENCE,
    "gh pr view 76 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(P + "pr-merge.json").strip(),
    FENCE,
]) + NL
# ---------------- README
L = []
def A(s): L.append(s)
A("# m33 · PR #76 合并后的回测；第 42 轮第三次复查的结论和任务书；闸和来源清单两道核对的实测")
A("")
A("这一页是第 43 轮第一笔（PR #77）的证据。合并记录（" + T("merge.txt") + "）和读数都是脚本（" + T("patches/mk33.py") + "）从输出文件和 git 里读出来的；每一节写明是在哪里、由谁跑的。")
A("")
A("## 1. PR #76 合并")
A("")
A("合并前 gh 报的是 MERGEABLE、CLEAN——作者合并前在屏幕上看到的，没有留下输出文件。合并之后 gh 记下的状态在下面 merge.txt 的末尾。")
A("")
A(FENCE)
for l in MERGE.rstrip(NL).split(NL):
    A(l)
A(FENCE)
A("")
A("## 2. 合并后回测（都在 " + T(MC) + " 的干净检出上；" + START + " 起跑，" + END + " 收）")
A("")
A("| 核对 | 在哪里跑的 | 结果 |")
A("|---|---|---|")
A("| 全量 " + T("python3 -m pytest -q -p no:cacheprovider scripts/tests") + " | 游离检出 " + T("/tmp/bot-wt/r42pm") + "（跑之前 git status --porcelain 为空）；驱动是作者写的 post-merge-full.sh，输出 " + T("pytest.txt") + " | " + T(PT) + "，退出码 0 |")
A("| " + T("scripts/tests/model_check_test.sh") + " | 同上；" + T("model-check.txt") + " | pass=15 fail=0，退出码 0 |")
A("| 三个文档守卫 | 同上；" + T("doc-guards.txt") + " | " + T(GT2) + "，退出码 0 |")
A("| m32 入库的 " + T("verify-r42.sh") + "（十二步） | 游离检出 " + T("/tmp/bot-wt/r42p") + "（同一个合并提交的另一个干净检出；作者手敲的命令，stdout 在 " + T("verify.stdout") + "）；输出 " + T("verify-r42.out") + " | PASS：十二步都 rc=0；五个文档和提交里的逐字节相同；m32 逐字节重出 " + M32N.group(1) + " 行 " + M32N.group(2) + " 个文件；检出还原干净 |")
A("| m31 入库的 " + T("verify-r41.sh") + "（八步） | 同上；" + T("verify-r41.out") + " | 八步都 rc=0、m31 逐字节重出；只有「五个文档和提交里的不一样」、整遍 FAIL——预期：那个脚本只适用于文档停在第 41 轮状态的提交 |")
A("| m1、m26 到 m32 八个证据目录 " + T("sha256sum -c") + " | 同上；" + T("sums.txt") + " | 都是 rc=0 |")
A("")
A("起跑时负载 " + LOAD + "；收的时候检出还是干净的（" + T("driver.out") + "）。入库的验收清单没有重跑：第 42 轮在 " + T(PM) + " 上跑过 14 步一致（m32 的 " + T("accept/") + "），而 PR #76 没动 " + T("scripts/") + "、" + T("app/") + "。20 单元见 2b。")
A("")
A("## 2b. 20 单元在合并提交上重跑（第 43 轮；" + SKS + " 起跑，" + SKE + " 收）")
A("")
A("AC-5 的 20 单元（" + T("m3-soak-20-2026-12-08/scripts/soak-20.sh") + "，无界面引擎，DS-Bot 0.4.7）在 " + T(MC) + " 的干净检出 " + T("/tmp/bot-wt/r42pm") + " 上重跑（驱动是作者写的 soak-b.sh，和第 38 轮那遍同一个；上一次是第 37 轮在 " + T("9a737779") + " 上，PR #74、#75、#76 三次合并之后都没有重跑）。"
  + "20 个单元都是 OK（" + "、".join(k + " " + str(KINDS.count(k)) + " 次" for k in sorted(set(KINDS))) + "）；六项汇总都是 0：" + T(SUMM) + "；" + T("SOAK RESULT: PASS") + "，退出码 0。"
  + "收引擎那一行：" + T(ENG) + "。3 次会话段轮转都成了（Chief 换段之后插件 0.5 秒左右跟上）；第 2 次轮转的头一次尝试被拒（" + RT + "，日志写「轮转第 1 次没成」：" + T("bot/refused") + "：「Wait for the current turn to finish before starting a new part」——K-023 说的就是它：/new-part 只在 Bot 空闲时可用），" + RT2 + " 重试成了。脚本自己的汇总：" + T(SUMML) + "。"
  + "起跑和收尾时 Xvfb 都是 0。原件在 " + T("soak/") + "（soak.out、driver.out）；试验目录 /tmp/r42-run/soak20（约 219M：soak-out/、home）没有入库。")
A("")
A("## 3. 第 42 轮第三次复查（review-r42b，在 " + T(SH) + " 上）")
A("")
A(RECHK3)
A("")
A("全文和任务书：" + T("reviews/recheck42-3.md") + "、" + T("reviews/recheck42-3-prompt.md") + "；结论 " + str(R3L) + " 行，入库时的 sha256 前 16 位是 " + REV_SHA["recheck42-3.md"] + "、" + REV_SHA["recheck42-3-prompt.md"] + "；原件的修改时间是 " + REV_MTIME["recheck42-3.md"] + "、" + REV_MTIME["recheck42-3-prompt.md"] + "。")
A("")
A("3 条不阻塞的处置就在这一笔（按合并前的约定，PR #76 合并之后不再为不阻塞的意见另开提交）：(1)「在哪个检出里跑的当时没有记下来」不准——PR 正文在合并前已经照实改了，work/LOG.md 和 H-252 里的同一句在这个提交改准（H-254）；(2)" + T("patches/gate-test.sh") + " 的两处改掉（等 go 等的是核对脚本自己的输出；只清这个临时小仓自己登记的那个 worktree），表重出，见第 4 节（H-255）；(3) 入库脚本里 src-check 那一行改成对不上就停（" + T("patches/build-43.sh") + " 第 3b 步，H-256）。")
A("")
A("## 4. 闸的六条路和来源清单的变异（这一笔的入库脚本）")
A("")
A("把这一笔入库脚本里「提交之前先核对」那一段原样拿出来（改前的取自 " + T("2c286ca7") + " 的 m32 入库脚本，改后的取自 " + T("patches/build-43.sh") + "），在临时小仓里配六种核对脚本各跑一遍（" + T("patches/gate-test.sh") + "；原件 " + T("gate-test.txt") + "）。和 m32 第 6 节那一张相比改了两处：等 go 的文件改对（上一版在 run.log 里等，go 其实写在核对脚本自己的输出里，六条信号路各空等 10 秒）；只清这个临时小仓自己登记的那个 worktree（上一版按「比跑之前多出来的」算，别的会话恰好同时新开的会被当成自己的）。整遍 " + T(TOT) + "（上一版 63 秒）。")
A("")
A(FENCE)
for l in GT:
    A(l)
A(FENCE)
A("")
A("读法和 m32 第 6 节一样：改后在「核对脚本在建 verify.out 之前退出」「核对脚本不存在」「跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL」五条路上都留下一个 worktree；改后只有 SIGKILL 那条路收不了，其余五条路都回到起跑前的条数，该不过的照样不过，暂存的树十二次前后都相同。入库的那一份做好之后又照跑一遍，old / new 十二行规范化后逐行相同（" + T("gate-test-rerun.txt") + "）。")
A("")
A("来源清单的核对（H-248 那一种）：拿 m33 里入库的 " + T("patches/mk33.py") + " 做一个拿掉来源清单一行的副本，干跑 rc=1、断言信息是「目录里有、来源清单里没有的文件」；没改过的 rc=0（" + T("patches/src-check.sh") + "；原件 " + T("src-check.txt") + "）。入库脚本每跑一遍都重做这个变异，拦不住就停；入库的 " + T("src-check.txt") + " 里记的 mk33.py 的 sha256 前 16 位要和入库的那一份相同，对不上也停。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify.stdout、verify-r42.out、verify-r41.out、pr-merge.json | 合并后回测的输出（不在 soak/ 下的那一些）：前三个和 driver.out 是 post-merge-full.sh 在 " + T("/tmp/bot-wt/r42pm") + " 上留下的（driver.out 是驱动的 stdout）；sums.txt、verify.stdout、verify-r42.out、verify-r41.out 是作者在 " + T("/tmp/bot-wt/r42p") + " 上手敲命令留下的；pr-merge.json 是 gh pr view 76 的输出 |")
A("| merge.txt | 合并记录（mk33.py 用 git 和 pr-merge.json 生成） |")
A("| soak/ | 20 单元在合并提交上重跑的原件：soak.out（soak-20.sh 自己的输出，81 行）、driver.out（驱动的 stdout，起跑和收尾两行）；试验目录没有入库 |")
A("| gate-test.txt | 第 4 节那张表的原件：" + T("patches/gate-test.sh") + " 的输出（入库脚本的闸在六条路上的收尾，改前、改后各一遍） |")
A("| gate-test-rerun.txt | 入库之后又照跑了一遍 " + T("patches/gate-test.sh") + " 的输出（没带 --freeze；最后一行是它自己和入库那一份的比较） |")
A("| src-check.txt | " + T("patches/src-check.sh") + " 的输出：拿入库的 mk33.py 做变异，看来源清单的核对拦不拦得住 |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
pat = sorted(k for k, _ in SRC if k.startswith("patches/"))
want = set(k.split("/", 1)[1] for k in pat)
have = set(os.listdir(D + "patches")) if os.path.isdir(D + "patches") else set()
assert not (have - want), ("m33 的 patches/ 目录里有、来源清单里没有的文件（来源清单是不是被改掉了？）", sorted(have - want))      # H-248：拿目录对来源清单
if not WRITE:
    assert want <= have, ("来源清单里有、m33 的 patches/ 目录里没有的文件", sorted(want - have))
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（第 43 轮回测用的是 /tmp/bot-wt/r42pm，核对脚本用的是 /tmp/bot-wt/r42p）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/verify-r43.sh . /tmp/m33-verify   # 这一轮的五个文档从 80aeb909 重放（要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在）")
A("bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/gate-test.sh . 2c286ca7   # 第 4 节那张表照跑一遍，只写 /tmp/r43-run/gate-test-run/，末行应当是「规范化后相同」")
A("bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/src-check.sh . work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/mk33.py   # 来源清单的变异，末行应当是「结论：拦住了」")
A(FENCE)
A("")
text = NL.join(L) + NL
for rel, src in SRC:
    assert os.path.isfile(src), ("要入库的文件不在", rel, src)
for k in REV:
    assert T("reviews/" + k) in text, k
ALL = SRC
assert sorted(k for k, _ in ALL) == sorted(set(k for k, _ in ALL))
if WRITE:
    os.makedirs(D + "reviews", exist_ok=True)
    for rel, src in ALL:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in ALL:
    if os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
if os.path.exists(D + "merge.txt"):
    assert rd(D + "merge.txt") == MERGE, "merge.txt 入库之后被换掉了"
for k, v in REV_SHA.items():
    assert sha16(REV_SRC[k]) == v, ("审查者原件的拷贝变了", k, sha16(REV_SRC[k]), v)
    got = sha16(D + "reviews/" + k)
    assert got == v, ("reviews/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
cur = rd(D + "README.md") if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))
    if not WRITE:
        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）
    os.makedirs(D, exist_ok=True)
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
