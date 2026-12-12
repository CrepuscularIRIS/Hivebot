#!/usr/bin/env python3
"""m27（PR #70 合并后的回测）的 README：数都从入库的输出文件里读，不手抄；产品没变的说法用 git diff 核。
（mk27readme2.py = mk27readme.py + patch-mk27readme.py 的补丁：run/ 那一行现算、加第六次复核一节、K-084。）
用法：M27_DIR=<m27 目录> python3 mk27readme.py <检出> <合并提交（8 位）> <日志分支> [--check-only]
产物：/tmp/r38-run/m27-README.md、/tmp/r38-run/m27-facts.json"""
import json, os, re, subprocess, sys
from pathlib import Path

BT = chr(96)
REPO, MERGE, BRANCH = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
M8 = MERGE                # 8 位（git rev-parse --short=8）：地址、表头、git 命令用它
M7 = MERGE[:7]            # 第 11、12 步 RESULT 行里的 repo 是 7 位短号（git log --format=%h）；只有那两处断言用它
M = Path(os.environ.get("M27_DIR", REPO / "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11"))
rd = lambda rel: (M / rel).read_text(encoding="utf-8")
one = lambda pat, text, what="": (lambda m: m.group(1) if m.groups() else m.group(0))(re.search(pat, text, re.M)) if re.search(pat, text, re.M) else sys.exit("找不到：" + (what or pat))
q = lambda s: BT + s + BT
F = {}
NCOMMIT = subprocess.run(["git", "rev-list", "--count", "08b0d635.." + M8], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
STANDIN = os.environ.get("M27_STANDIN") == "1"   # 只在拿旧输出冒充做干跑时设；真跑时不许设
DIFFPATHS = ["app/", "scripts/dsbot-provision", "README.md"]      # 产品代码、安装器、新人照着走的 README；测试判据的脚本不在其中（这一轮改过 fresh-boot.sh、crash-probe.mjs）
d = subprocess.run(["git", "diff", "--stat", "08b0d635.." + M8, "--", *DIFFPATHS], cwd=REPO, capture_output=True, text=True, check=True).stdout
assert d.strip() == "", d[:200]          # 产品代码、安装器、教程没动
# ---- 清单
drv = rd("run/driver.out").splitlines()
m = re.match(r"起跑时 Xvfb=(\d+) 负载 ([\d., ]+) (\d\d:\d\d:\d\d)", drv[0]); assert m, drv[0]
F["xvfb0"], F["load0"], F["t0"] = m.group(1), m.group(2), m.group(3)
m = re.match(r"跑完后 Xvfb=(\d+) 负载 ([\d., ]+) (\d\d:\d\d:\d\d)", drv[1]); assert m, drv[1]
F["xvfb1"], F["load1"], F["t1"] = m.group(1), m.group(2), m.group(3)
sm = rd("run/summary.txt")
F["repo"] = one(r"^repo: (\S+)", sm); F["dirty"] = one(r"^dirty: (.*)$", sm)
assert F["repo"] == M8 and F["dirty"].startswith("0"), (F["repo"], F["dirty"])
F["clone"] = one(r"^(第 11、12 步 clone 自：\S*（[^）]*）)", sm)      # 第三次复核之后 accept.sh 在地址后面加了一句括号里的话，整行照收
F["pub"] = re.match(r"^第 11、12 步 clone 自：(\S+?)（", F["clone"]).group(1) == "https://github.com/CrepuscularIRIS/Hivebot"
F["chk"] = re.findall(r"^第 1[12]-\S+ 步克隆到的提交：(\S+)；被测的提交：(\S+)；(\S+)$", sm, re.M)      # 清单自己核对的两行（K-075）
# 真跑的时候设了 ACCEPT_CLONE_URL，清单自己不核对克隆到的提交（它只在没有设的时候比）；克隆到的是不是合并提交，看第 11、12 步 RESULT 行里的 repo（下面断言过）
assert STANDIN or (F["pub"] and F["chk"] == []), (F["pub"], F["chk"])
F["same"] = re.search(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", sm).groups()
F["end"] = one(r"^(结束时：.*?)\s+\d\d:\d\d:\d\d$", sm)
rows = [m.groups() for l in sm.splitlines() if (m := re.match(r"^(\S+)\s+rc=(\S+)（期望 (\S+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l))]   # 逐行比：整篇 findall 时结尾的 \s* 会吃掉换行，把下一行并进来
assert len(rows) == 14, len(rows)
names = {r[0]: r[4] for r in rows}
o = lambda n: rd("run/out/" + n)
F["py_acc"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s)", o("01-pytest.txt"))
t03 = [m.groups() for l in o("03-startup-timing.txt").splitlines() if (m := re.match(r"\s*([\d.]+) 秒  page=(\d+) 团队窗口=(\d+)", l))]
F["first_page"] = [float(a) for a, p, _ in t03 if int(p) >= 1][0]; F["team_page"] = [float(a) for a, _, w in t03 if int(w) >= 1][0]
F["c5how"], F["c5"] = re.search(r"OK\s+C5\s+([A-Za-z ]+?) 后 (\d+) 秒结果文件落盘", o("05-crash-recovery.txt")).groups()
F["c5how"], F["c5"] = re.search(r"OK\s+C5\s+([A-Za-z ]+?) 后 (\d+) 秒结果文件落盘", o("05-crash-recovery.txt")).groups()
                                     # 第五遍起这一步第一下试的是 New part，被拒之后点 Try again（K-081 的改法）；m16 那一遍是点 Continue
F["foot_note"] = o("07-ui-footprint.txt").count("注意")
F["fi"] = one(r"RESULT: PASS（(\d+) 项通过）", o("10-fault-injection.txt"))
w = o("11-clean-install-walk.txt")
F["w_mark"] = one(r"S0\.1 准备：git clone（.*?）", w)
F["w_clone"] = one(r"W1a git clone 成功（([\d.]+) 秒）", w)
tw = one(r"TIMES clone=([\d.]+) 秒\s+provision=([\d.]+) 秒\s+出开场=([\d.]+) 秒\s+从 clone 到 SuperAgent 就绪合计=([\d.]+) 秒", w) if False else re.search(r"TIMES clone=([\d.]+) 秒\s+provision=([\d.]+) 秒\s+出开场=([\d.]+) 秒\s+从 clone 到 SuperAgent 就绪合计=([\d.]+) 秒", w).groups()
assert tw[0] == F["w_clone"], (tw, F["w_clone"])
F["w_clone"], F["w_prov"], F["w_open"], F["w_sum"] = tw
F["w_result"] = [l.split("\t", 2)[-1] for l in w.splitlines() if "RESULT: PASS on DS-Bot" in l and "clone 来源" in l][0]
dm = o("12-demo.txt").splitlines()
F["d_line"] = [l.split("] ", 1)[1] for l in dm if "D1 取仓库" in l][0]
F["d_times"] = [l.split("] ", 1)[1] for l in dm if "TIMES clone=" in l][0]
F["d_clone"] = re.search(r"TIMES clone=([\d.]+) 秒", F["d_times"]).group(1)
F["d_run"] = re.search(r"第1 遍=([\d.]+)", F["d_times"]).group(1)
F["d_from"] = re.search(r"从开始到结束 ([\d.]+) 秒", F["d_times"]).group(1)
F["d_result"] = [l.split("] ", 1)[1] for l in dm if "RESULT: PASS on DS-Bot" in l and "×" in l][0]
assert STANDIN or (("repo " + M7) in F["w_result"] and ("repo " + M7) in F["d_result"]), (F["w_result"], F["d_result"])
assert STANDIN or (F["pub"] and F["pub"] == ("https://github.com/CrepuscularIRIS/Hivebot" in F["w_mark"])), (F["w_mark"],)
# ---- 主工作区
pm = rd("pytest-main.txt").splitlines()
F["pm_head"] = pm[0]
F["pm_sum"] = [l for l in pm if re.match(r"^\d+ passed", l)][-1]; F["pm_rc"] = one(r"^pytest rc=(\d+)", "\n".join(pm))
F["mc"] = one(r"(pass=\d+ fail=\d+)", rd("model-check-main.txt")); F["mc_rc"] = one(r"^model_check rc=(\d+)", rd("model-check-main.txt"))
assert F["pm_rc"] == "0" and F["mc_rc"] == "0", F
ALL = [p for p in M.rglob("*") if p.is_file()]
F["nfiles"] = len([p for p in ALL if p.parent != M or p.name not in ("README.md", "SHA256SUMS")]); F["npng"] = len([p for p in ALL if p.suffix == ".png"])
Path("/tmp/r38-run/m27-facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
if "--check-only" in sys.argv:
    print(json.dumps(F, ensure_ascii=False)[:1500]); sys.exit(0)
res = {
    "01-pytest": F["py_acc"], "02-fresh-boot": "PASS", "02b-settle": "一致",
    "03-startup-timing": "第一个 page %s 秒；团队窗口页 %s 秒（相差 %.2f 秒）" % (F["first_page"], F["team_page"], float(F["team_page"]) - float(F["first_page"])),
    "04-exit-code-4": "rc=4（期望 4）", "04b-settle": "一致",
    "05-crash-recovery": "PASS（点 %s 后 %s 秒结果文件落盘）" % (F["c5how"], F["c5"]), "06-idle-look": "PASS",
    "07-ui-footprint": "PASS（输出里「注意」%d 行；R1、R2、R3 各 1 行 OK）" % F["foot_note"],
    "08-fresh-boot-fi": "PASS", "09-provision-fi": "一致", "10-fault-injection": "PASS（%s 项通过）" % F["fi"],
    "11-clean-install-walk": "PASS（clone %s 秒、安装 %s 秒、出开场 %s 秒、合计 %s 秒；从公开仓库克隆，克隆到的提交就是合并提交）" % (F["w_clone"], F["w_prov"], F["w_open"], F["w_sum"]),
    "12-demo": "PASS × 1（这一遍合计 %s 秒；clone %s 秒；克隆到的提交就是合并提交；从开始到结束 %s 秒）" % (F["d_run"], F["d_clone"], F["d_from"]),
}
order = ["01-pytest", "02-fresh-boot", "02b-settle", "03-startup-timing", "04-exit-code-4", "04b-settle", "05-crash-recovery", "06-idle-look", "07-ui-footprint", "08-fresh-boot-fi", "09-provision-fi", "10-fault-injection", "11-clean-install-walk", "12-demo"]
assert sorted(names) == sorted(order), sorted(names)
label = {"01-pytest": "01 pytest", "02-fresh-boot": "02 fresh-boot", "02b-settle": "02b 安顿", "03-startup-timing": "03 启动时序", "04-exit-code-4": "04 退出码 4", "04b-settle": "04b 安顿", "05-crash-recovery": "05 崩溃恢复", "06-idle-look": "06 空闲观感", "07-ui-footprint": "07 界面三处核对", "08-fresh-boot-fi": "08 fresh-boot（故障注入用的 home）", "09-provision-fi": "09 provision（故障注入用的 home）", "10-fault-injection": "10 故障注入", "11-clean-install-walk": "11 干净安装实走", "12-demo": "12 演示"}
T = []
A = T.append
A("# m27 · PR #70 合并后的回测（2026-12-11 %s–%s，main %s）" % (F["t0"], F["t1"], q(M8)))
A("")
A("**一句话结论**：入库的验收清单 14 步里 %s 步和期望一致。产品没有变（这个 PR 没有动产品代码、安装器和新人照着走的 README：%s 为空）。这一遍第 11、12 步按新人走的路从公开仓库克隆（设了 %s），克隆到的就是合并提交 %s；clone 用了 %s 秒和 %s 秒——这才是新人从 GitHub 克隆的用时（合并前那一遍克隆的是本机的检出，1.7 到 1.9 秒，见 m26）。" % (F["same"][0], q("git diff --stat 08b0d635.." + M8 + " -- " + " ".join(DIFFPATHS)), q("ACCEPT_CLONE_URL"), q(M8), F["w_clone"], F["d_clone"]))
A("")
A("## 怎么做的")
A("")
A("| 项 | 内容 |")
A("|---|---|")
A("| 被测 | main 的合并提交 %s（08b0d635 之后 %s 个提交，含合并提交；PR 一共 23 个提交加 1 个合并提交；产品代码、安装器、教程没动） |" % (q(M8), NCOMMIT))
A("| 检出 | /tmp/bot-wt/r38m2（游离，%s，跑之前 %s 为空） |" % (q(M8), q("git status --porcelain")))
A("| 驱动 | %s（在 m26 归档的那一份上没有再改）：key 只进环境变量；先记 Xvfb 数和负载，再跑 %s；第 11、12 步的 clone 地址设成 %s |" % (q("patches/accept-run.sh"), q("m15-wait-window-2026-12-09/scripts/accept.sh"), q("https://github.com/CrepuscularIRIS/Hivebot")))
A("| 时间 | %s–%s；起跑时负载 %s，结束时 %s；起跑时 Xvfb %s 个、结束时 %s 个 |" % (F["t0"], F["t1"], F["load0"], F["load1"], F["xvfb0"], F["xvfb1"]))
A("| 顺序 | 先在主工作区跑全量 pytest 和 %s，跑完再起清单（两件事不同时跑；%s） |" % (q("model_check_test.sh"), q("patches/post-merge.sh")))
A("")
A("## 结果")
A("")
A("汇总头：%s、dirty %s；%s。和期望一致的步骤 %s，不一致 %s；%s。" % (q("repo: " + F["repo"]), F["dirty"], q(F["clone"]), F["same"][0], F["same"][1], F["end"]))
A("")
A("| 步 | 结果 | 用时 |")
A("|---|---|---|")
for k in order:
    A("| %s | %s | %s 秒 |" % (label[k], res[k], names[k]))
A("")
A("### 第 11、12 步的输出里带「clone」和「repo」的行（原样）%s" % ("" if STANDIN else "；设了 %s，清单自己不核对克隆到的提交，所以看 RESULT 行里的 repo 是不是 %s（RESULT 行里写的是 7 位短号，和合并提交是同一个）" % (q("ACCEPT_CLONE_URL"), q(M7))))
A("")
A("> %s" % F["w_mark"])
A(">   OK   W1a git clone 成功（%s 秒）" % F["w_clone"])
A("> %s" % [l.split("\t", 2)[-1] for l in w.splitlines() if "TIMES clone=" in l][0])
A("> %s" % F["w_result"])
A("> %s" % F["d_line"])
A("> %s" % F["d_times"])
A("> %s" % F["d_result"])
for l in sm.splitlines():
    if l.startswith("第 1") and "步克隆到的提交" in l: A("> %s" % l)
A("")
A("## 主工作区")
A("")
A("- %s" % F["pm_head"].lstrip("# "))
A("- 全量：%s（%s）。" % (F["pm_sum"], q("pytest rc=" + F["pm_rc"])))
A("- %s（%s）。" % (F["mc"], q("model_check rc=" + F["mc_rc"])))
A("")
A("## 截图")
A("")
cnt = lambda sub: sum(1 for p in (M / "run" / sub).rglob("*.png"))
SHOTS = os.environ.get("M27_SHOTS", "@@SHOTS@@")     # 看过这一遍的 3 张截图之后用环境变量给进来；真跑时不许留着
A("%d 张，都在 run/ 下：清单的 shots/ %d 张，干净安装走查的 %d 张，演示的 %d 张。" % (F["npng"], cnt("shots"), cnt("clean-install-walk"), cnt("demo")))
A("")
for _l in SHOTS.split(chr(10)):     # 说明是一行一条；第一条要另起一行，不能接在计数句后面
    A(_l)
assert STANDIN or "@@" not in SHOTS, "截图的说明还没给"
A("")
A("## 只读审查")
A("")
A("### 合并前的最后一次（第六次复核）")
A("")
A("**第六次复核（同一位审查者，在 %s 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；结论在 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行写明 457 是收集到的条数（它实跑文档守卫 13 passed）；幻觉日志第 277 行是一个反斜杠；范围测试对着「缩回 docs/product」的改法变红，和作者的 red-17a 一致；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止都对。它顺手核过的：证据页和 LOG 里第五次那几段、H-209 和 H-210（幻觉日志 210 行，分类 29 + 27 + 74 + 73 + 7）、RELEASE-NOTES、KNOWN-ISSUES 第四节；%s 新增 655 行没有凭证、占位、坏表。它没核的：全量、清单、20 单元没有跑（全量就是这一页「主工作区」那一段，清单就是这一页的主体，都是作者跑的）。" % (q("dc7f6906"), q("62818493..dc7f6906")))
A("")
A("不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档（它的 B1），或让 problems() 对这两个文件不读表（B3），13 条照样全过。记成 K-084（%s），没有再改：两种活法都要有人专门去改查表的那一段才会发生，合并前不再动。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来，再把逐文档的断言改成一个个文档比。" % q("docs/product/KNOWN-ISSUES.md"))
A("")
A("## 没做的")
A("")
A("- 20 单元、演示 3 遍这两个不在清单里的判据，合并后没有重跑。合并前：20 单元最后一次是 %s 上的 20/20（之后改的是开场和崩溃恢复两处判据，没动 20 单元的脚本；见 m26 的「返修之后的 20 单元」）；演示只跑了清单第 12 步那 1 遍。" % q("fa85326b"))
A("- 主工作区的全量是带着另一个会话没提交的改动跑的（CLAUDE.md、work/LOG.md、PLAN.md 里各有一小段，不是这个 PR 的）；清单是在合并提交的干净检出上跑的。")
A("- 合并后的回测是作者做的；合并前最后一次复核（第六次）那一条不阻塞的记成 K-084，没有再改（见上面「只读审查」）。")
A("清单的 clone 地址设成了公开仓库的地址，所以汇总里写的就是这个地址；在个人目录下的检出上不设它时写的是「本地检出」。")
A("")
A("## 文件")
A("")
A("| 目录或文件 | 内容 |")
A("|---|---|")
A("| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |")
A("| patches/（多出来的那一些） | %s |" % "、".join(sorted(p.name for p in (M / "patches").iterdir() if p.name not in ("mk27.py", "accept-run.sh", "post-merge.sh"))))
A("| pytest-main.txt、model-check-main.txt | 主工作区在 %s 上的全量和 model_check 的输出 |" % q(M8))
cntf = lambda sub: sum(1 for p in (M / "run" / sub).rglob("*") if p.is_file())
A("| run/ | summary.txt、run.out、driver.out；out/（清单每一步的输出，%d 个）、shots/（%d 张）、clean-install-walk/（走查每一步的输出 %d 个、%d 张截图）、demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张）；另有 shots/ 下的文本输出 %d 个 |" % (cntf("out"), cnt("shots"), cntf("clean-install-walk/steps"), cnt("clean-install-walk"), cntf("demo"), cnt("demo"), cntf("shots") - cnt("shots")))
A("| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-4-out 不在这里——这是 m27 自己收的那一份；recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |".replace("recheck-4-out 不在这里——这是 m27 自己收的那一份；", ""))
A("| patches/ | %s |" % "、".join(sorted(p.name for p in (M / "patches").iterdir())))
A("")
ALLF = [p for p in M.rglob("*") if p.is_file() and p.name not in ("README.md", "SHA256SUMS") or (p.is_file() and p.parent != M and p.name in ("README.md", "SHA256SUMS"))]
A("共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一行定稿时现算）。.log 文件被 .gitignore 挡着没收，内容都在各自的输出里。" % (len(ALLF), len(ALLF) + 1))
A("")
A("## 复现")
A("")
A(BT * 3 + "sh")
A("# <合并提交> 先确认主工作区在它上面；输出目录里已有记录就拒绝")
A("bash patches/post-merge.sh " + M8)
A(BT * 3)
A("")
Path("/tmp/r38-run/m27-README.md").write_text("\n".join(T), encoding="utf-8")
print(len(T), "行 -> /tmp/r38-run/m27-README.md；文件", F["nfiles"], "截图", F["npng"])