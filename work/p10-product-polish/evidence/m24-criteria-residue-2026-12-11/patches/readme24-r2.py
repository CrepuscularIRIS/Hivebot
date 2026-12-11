#!/usr/bin/env python3
"""第 37 轮只读审查返修的文档补丁 f2（B）：m24 的 README。数从输出文件里读。用法：python3 readme24-r2.py <检出> [--write]"""
import json, re, statistics, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
RUN = Path("/tmp/r37-run"); RF = Path("/tmp/bot-r37-accept/rerun-f")
p = REPO / "work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/README.md"
t = p.read_text(encoding="utf-8")


def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:50])
    t = t.replace(old, new)


soak = (RUN / "soak-f/soak.out").read_text(encoding="utf-8", errors="replace")
drv = (RUN / "soak-f/driver.out").read_text(encoding="utf-8")
data = json.loads(Path("/tmp/bot-r37-soak-f/soak-out/soak.json").read_text(encoding="utf-8"))
units = data["units_detail"]; normal = [u for u in units if u.get("kind") == "normal"]
assert len(units) == 20 and sum(1 for u in units if u.get("ok")) == 20 and "SOAK RESULT: PASS" in soak and "FAIL" not in soak
f_s = sorted(float(u["fileMs"]) / 1000 for u in normal); t_s = sorted(float(u["totalMs"]) / 1000 for u in normal)
f1 = lambda x: "%.1f" % x
starts, rots, secs = re.search(r"引擎启动 (\d+) 次；轮转 (\d+) 次；总耗时 ([\d.]+) 秒", soak).groups()
med, first, last = re.search(r"正常单元耗时中位数 ([\d.]+) 秒（前 6 个 ([\d.]+) 秒，后 6 个 ([\d.]+) 秒）", soak).groups()
assert med == f1(statistics.median(t_s))
warm = re.search(r"暖场：Chief ([\d.]+) 秒 回了 PONG", soak).group(1)
inter = re.findall(r"(正常退出|崩溃) （单元 (\d+)，worker 开工后 ([\d.]+) 秒）", soak)
res = re.findall(r"单元 (\d+)/20（(?:graceful-stop|crash)）：OK — 结果文件 ([\d.]+) 秒", soak)
assert len(inter) == 3 and len(res) == 3
start = re.search(r"soak start (\d\d:\d\d:\d\d)", soak).group(1); end = re.search(r"soak rc=0 (\d\d:\d\d:\d\d)", soak).group(1)
loads = re.findall(r"负载 ([\d.]+)", drv); assert len(loads) == 2
refused = len(re.findall(r"轮转第 \d+ 次没成", soak))
fd = (RF / "rerun-07.driver").read_text(encoding="utf-8")
fr = re.findall(r"run (\d): rc=(\d+) (\d\d:\d\d:\d\d) (\d+) notes; (\d+) OK lines", fd)
assert len(fr) == 3 and all(r[1] == "0" and r[3] == "0" and r[4] == "3" for r in fr)
f_start = re.search(r"rerun start (\d\d:\d\d:\d\d)", fd).group(1); f_end = re.search(r"rerun end (\d\d:\d\d:\d\d)", fd).group(1)


def sb(a, b):
    return int(b[0:2]) * 3600 + int(b[3:5]) * 60 + int(b[6:8]) - int(a[0:2]) * 3600 - int(a[3:5]) * 60 - int(a[6:8])


f_secs = "、".join(str(sb(x, r[2])) for x, r in zip((f_start, fr[0][2], fr[1][2]), fr))
SOAK = ("（" + start + "–" + end + "，负载 " + loads[0] + " 到 " + loads[-1] + "）：**20/20**，" + secs + " 秒；引擎启动 " + starts + " 次、轮转 " + rots + " 次；暖场 " + warm + " 秒回了 PONG。正常单元 "
        + str(len(normal)) + " 个：结果文件 " + f1(f_s[0]) + " 到 " + f1(f_s[-1]) + " 秒落盘、中位数 " + f1(statistics.median(f_s)) + " 秒；单元总耗时 " + f1(t_s[0]) + " 到 " + f1(t_s[-1]) + " 秒、中位数 " + med
        + " 秒（脚本印的和用 " + BT + "soak.json" + BT + " 复算的一样；前一半 " + first + " 秒、后一半 " + last + " 秒）。三次中断都在 worker 开工后 " + "、".join(x[2] for x in inter) + " 秒，结果文件在 "
        + "、".join(x[1] for x in res) + " 秒落盘。")
FOOT = ("（" + f_start + "–" + f_end + "，同一个 home " + BT + "/tmp/bot-r37-accept/trial/home-fresh" + BT + "）：3 遍都是 rc=0、没有「注意」、R1 R2 R3 全 OK，各 " + f_secs + " 秒")

# 标题、一句话结论、怎么做的
rep("（2026-12-11 01:10–03:55，分支 " + BT + "p10-r37-criteria-residue" + BT + "，PR #68）", "（2026-12-11 01:10–05:45，分支 " + BT + "p10-r37-criteria-residue" + BT + "，PR #68；04:45 只读审查通过，返修 " + BT + "3a851ca0" + BT + "）")
rep("测的是公开仓库当时的主干，不是被测提交。\n",
    "测的是公开仓库当时的主干，不是被测提交。**只读审查（合并前）通过**：必改 0 条、不阻塞 11 条；要动判据和测试的都改了（" + BT + "3a851ca0" + BT + "），修后入库清单第 07 步又跑了 3 遍、20 单元又跑了一遍，都过。\n")
rep("上的四个提交，见下一节 |", "上的五个提交，见下一节 |")
rep("清单第 07 步的重跑和演示的重跑用 " + BT + "/tmp/bot-wt/r37n" + BT + "（" + BT + "61844b06" + BT + "） |",
    "清单第 07 步的重跑和演示的重跑用 " + BT + "/tmp/bot-wt/r37n" + BT + "（" + BT + "61844b06" + BT + "）；返修之后的重跑用 " + BT + "/tmp/bot-wt/r37f" + BT + "（" + BT + "3a851ca0" + BT + "） |")
rep("key 只进环境变量，不打印、不落盘 |", "返修之后的重跑：" + BT + "patches/rerun-f.sh" + BT + "。key 只进环境变量，不打印、不落盘 |")
# 改了什么
rep("| " + BT + "61844b06" + BT + " | 03:08:49 | 等设置窗左栏的那条等待改成只比文字的第一行（真界面上那一项是「Team」加角标「2」） |\n",
    "| " + BT + "61844b06" + BT + " | 03:08:49 | 等设置窗左栏的那条等待改成只比文字的第一行（真界面上那一项是「Team」加角标「2」） |\n"
    "| " + BT + "3a851ca0" + BT + " | 04:56:06 | 只读审查的返修（不阻塞的 1、2、3、5 条）：" + BT + "page_wait_eval" + BT + " 探针自己退出 1 时回 125——「没等到」和「页面出错」分得开（K-076）；开设置窗等菜单的上限 3 秒改成 8 秒（K-076）；"
    + BT + "soak.mjs" + BT + " 没做成那一步先把旧的 launcher 清掉、把引擎拉起来，轮转前等 Chief 的结果有人接（K-077）；审查者存活的 5 项变异各补一条测试 |\n")
rep("——20 单元用到的脚本第一个提交之后没再动过。", "；返修提交 " + BT + "3a851ca0" + BT + " 改了 " + BT + "page-wait.sh" + BT + "、" + BT + "gui-footprint-check.sh" + BT + "、" + BT + "soak.mjs" + BT + " 和三个测试文件。")
# 测试
rep("全量从 356 条到 385 条。这一轮碰到的测试文件现在各有：" + BT + "soak_wait_test.py" + BT + " 22、" + BT + "page_wait_test.py" + BT + " 16、" + BT + "verdict_library_test.py" + BT + " 26、",
    "全量从 356 条到 390 条（返修之前 385 条）。这一轮碰到的测试文件现在各有：" + BT + "soak_wait_test.py" + BT + " 24、" + BT + "page_wait_test.py" + BT + " 18、" + BT + "verdict_library_test.py" + BT + " 27、")
rep("先红的输出在 " + BT + "tdd/" + BT + "（" + BT + "red-1.txt" + BT + " 到 " + BT + "red-7.txt" + BT + "；绿的在",
    "先红的输出在 " + BT + "tdd/" + BT + "（" + BT + "red-1.txt" + BT + " 到 " + BT + "red-7.txt" + BT + "，返修的是 " + BT + "red-8-rework.txt" + BT + "；绿的在")
rep("| " + BT + "61844b06" + BT + " | 385 passed, 4 subtests passed in 207.51s | " + BT + "mutations/on-61844b06-pytest-d.txt" + BT + " |\n",
    "| " + BT + "61844b06" + BT + " | 385 passed, 4 subtests passed in 207.51s | " + BT + "mutations/on-61844b06-pytest-d.txt" + BT + " |\n"
    "| " + BT + "6a1b916f" + BT + " | 385 passed, 4 subtests passed in 206.59s；" + BT + "model_check_test.sh" + BT + " pass=15 fail=0 | " + BT + "mutations/on-6a1b916f-pytest-e.txt" + BT + "、"+ BT + "on-6a1b916f-model-check-e.txt" + BT + " |\n"
    "| " + BT + "3a851ca0" + BT + "（返修，只带代码和测试） | 2 failed, 388 passed in 212.03s。红的两条是这个提交没带上文档：两个证据目录的 " + BT + "SHA256SUMS" + BT + " 没重生成、验收表的 pytest 行没更新——提交之前没跑文档守卫（H-183），再下一个提交改 | " + BT + "mutations/on-3a851ca0-pytest-f.txt" + BT + " |\n")
# 变异
rep("这一轮之后全红。脚本在 " + BT + "patches/mutate-*.py" + BT + "。\n",
    "这一轮之后全红。脚本在 " + BT + "patches/mutate-*.py" + BT + "。\n\n"
    "返修提交 " + BT + "3a851ca0" + BT + " 上又跑了六份（" + BT + "mutations/on-3a851ca0-mut-*.txt" + BT + "，每份脚本自己的输出在同名的 " + BT + ".log.txt" + BT + " 里）：新的一批 16 项（F01 到 F16）全红；老的五份 106 项全红、3 项锚点过期跳过——写法变了：第一批的 R02、第二批的 R22、第三批的 R37，对应的新写法是 F09、F16、F15。合计不同的变异 125 项，全红。"
    "审查者自己做的 27 项里存活 5 项（A3、B8、C4、D4、E3），就是这次补测试的五处；它做完 27 项变异的记录在 " + BT + "reviews/reviewer-mutations/" + BT + "。\n")
# 重跑：返修之后
rep("## 第 07 步的那两行「注意」\n",
    "### 返修之后（被测 " + BT + "3a851ca0" + BT + "，作者）\n\n"
    "- 入库清单第 07 步单独重跑 3 遍" + FOOT + "。原始输出 " + BT + "rerun4/foot-1/" + BT + " 到 " + BT + "rerun4/foot-3/" + BT + "，驱动 " + BT + "rerun4/foot.driver" + BT + "。\n"
    "- 20 单元" + SOAK + "这一遍也有 " + str(refused) + " 次「轮转第 1 次没成：bot/refused」（Chief 的当前轮还没结束，" + BT + "new-part" + BT + " 被拒），等 10 秒重试成功；等 Chief 空下来的那一步本身没有超时。原始输出 " + BT + "rerun4/soak/" + BT + "。\n\n"
    "## 第 07 步的那两行「注意」\n")
# 审查与返修一节
TABLE = [
    "| 1 | R3 的「找不到」那一支走不到，等不到被报成「页面出错」 | 改了（" + BT + "3a851ca0" + BT + "）：探针自己退出 1 时 " + BT + "page_wait_eval" + BT + " 回 125。记成 K-076 |",
    "| 2 | 开设置窗等菜单只给 3 秒 | 改了：8 秒。并在 K-076 里 |",
    "| 3 | " + BT + "soak.mjs" + BT + " 没做成的那一支不重启引擎；轮转前 " + BT + "waitQuiet" + BT + " 的返回值没人接 | 改了：先把旧的 launcher 清掉、把引擎拉起来；超时记一条。记成 K-077 |",
    "| 4 | " + BT + "soak-20.sh" + BT + " 的 engines 个数是全机器口径 | 代码没改，记成 K-078（只是读数，不在通过条件里） |",
    "| 5 | 5 项变异存活（A3、B8、C4、D4、E3） | 各补一条测试；新做的变异 F01、F03、F06、F11、F13 变红 |",
    "| 6 | 五个证据页还说 K-069 到 K-073「留到下一轮」；m23 那句修法和实际不符 | 五页各补一句第 37 轮补记；m23 那句下面加了更正 |",
    "| 7 | 本页「绿的在 green-*.txt」不准（green-1 有 2 条红） | 改了（「测试」一节） |",
    "| 8 | 变异的数三个口径（PLAN 写 242、入库的 KILLED 259 行、不同的 109 项） | PLAN 改了；三个数各是什么见「变异检查」 |",
    "| 9 | 验收表清单那一行少一个句号 | 改了 |",
    "| 10 | H-164 说「没有留下东西」，其实主仓里留了一个空目录；H-167 一句读不通 | 空目录删了；两句改了 |",
    "| 11 | 入库的 " + BT + "mutate-r37.py" + BT + " 不是当时跑第一批的那一版；R06、R09 空号 | 当时那一版没有留底，补不回来；本页「文件」一节写明 |",
]
rep("## 截图\n",
    "## 只读审查（合并前，04:04–04:45）与返修\n\n"
    "审查者 review-r37（只读，另一个上下文）审 " + BT + "a16da02c..6a1b916f" + BT + "：**通过，必改 0 条、不阻塞 11 条**。它做了什么、没做什么，都在它的报告里（" + BT + "reviews/review-1.md" + BT + "）："
    "核了说法对证据（逐个到入库文件里找，没有对不上的）、修复的道理（对照 DS-Bot 0.4.7 的界面包，等待的锚点都在）、8 个测试文件和 " + BT + "model_check_test.sh" + BT + "、文档计数、K-075 属实、不该进公开仓的东西（46 张截图看了 13 张）；"
    "自己做了 27 项变异（22 红、5 活）；把作者的 5 份变异脚本在 " + BT + "6a1b916f" + BT + " 上复跑，109 项全红。它没跑全量、没重跑任何判据、没在真界面上走第 07 步。\n\n"
    "11 条不阻塞的意见和处置：\n\n| # | 审查意见 | 处置 |\n|---|---|---|\n" + "\n".join(TABLE) + "\n\n"
    "这些错记进了幻觉日志 H-174 到 H-184（H-183、H-184 是返修过程中新犯的）。返修的提交 " + BT + "3a851ca0" + BT + " 没有再请人看；它的复核见下面的补记。\n\n## 截图\n")
# 截图
rep("一共 46 张：演示（被测 " + BT + "9a737779" + BT + "）12 张，清单 13 张（崩溃恢复 4、故障注入 3、界面核对 3、空闲观感 3），第 07 步重跑 9 张，演示（被测 " + BT + "61844b06" + BT + "）12 张。",
    "一共 55 张：演示（被测 " + BT + "9a737779" + BT + "）12 张，清单 13 张（崩溃恢复 4、故障注入 3、界面核对 3、空闲观感 3），第 07 步重跑 9 张，演示（被测 " + BT + "61844b06" + BT + "）12 张，返修之后的第 07 步重跑 9 张。")
rep("其余的没有逐张打开看。", "其余的作者没有逐张打开看；只读审查者另外打开看了 13 张（清单那几步和演示的），画面干净、和读数对得上。")
# 没做的
rep("- 只读审查、合并后的回测：本页先于这两件事写；做了之后补记在这里和 " + BT + "work/LOG.md" + BT + "。\n",
    "- 合并后的回测：本页先于它写；做了之后补记在这里和 " + BT + "work/LOG.md" + BT + "。\n")
rep("- 20 单元没有在后三个提交上重跑（它们没动 20 单元用到的脚本）。\n",
    "- 20 单元只在 " + BT + "9a737779" + BT + " 和返修提交 " + BT + "3a851ca0" + BT + " 上跑过（" + BT + "d24b0f4b" + BT + "、" + BT + "5127bdde" + BT + "、" + BT + "61844b06" + BT + " 没动它用到的脚本）。\n"
    "- 返修之后演示 3 遍没有再跑（这次没动演示用到的脚本）；入库清单没有再跑整遍，只单独重跑了第 07 步。\n"
    "- 返修提交 " + BT + "3a851ca0" + BT + " 单独拿出来全量有 2 条红（见「测试」）；带着文档的下一个提交才全绿，它的输出见 " + BT + "mutations/" + BT + " 里以它自己的提交号命名的那一份（如果有）。\n")
rep("- K-075 没修。\n", "- K-075、K-078 没修。\n")
# 文件
rep("| " + BT + "tdd/" + BT + " | 先红后绿的输出（" + BT + "red-1.txt" + BT + " 到 " + BT + "red-7.txt" + BT + "、"+ BT + "green-*.txt" + BT + "） |",
    "| " + BT + "tdd/" + BT + " | 先红后绿的输出（" + BT + "red-1.txt" + BT + " 到 " + BT + "red-7.txt" + BT + "、返修的 " + BT + "red-8-rework.txt" + BT + "、"+ BT + "green-*.txt" + BT + "） |")
rep("（" + BT + "on-9a737779-*" + BT + "、" + BT + "on-d24b0f4b-*" + BT + "、" + BT + "on-5127bdde-*" + BT + "、" + BT + "on-61844b06-*" + BT + "） |",
    "（" + BT + "on-9a737779-*" + BT + "、" + BT + "on-d24b0f4b-*" + BT + "、" + BT + "on-5127bdde-*" + BT + "、" + BT + "on-61844b06-*" + BT + "、" + BT + "on-6a1b916f-*" + BT + "、" + BT + "on-3a851ca0-*" + BT + "；" + BT + "*.log.txt" + BT + " 是每份变异脚本自己的输出） |\n"
    "| " + BT + "rerun4/" + BT + " | 返修之后的重跑（被测 " + BT + "3a851ca0" + BT + "）：" + BT + "foot.driver" + BT + "、" + BT + "foot-1/" + BT + " 到 " + BT + "foot-3/" + BT + "（第 07 步的输出和各 3 张截图）、" + BT + "soak/" + BT + "（20 单元的 " + BT + "driver.out" + BT + "、" + BT + "soak.out" + BT + "、" + BT + "soak-out/" + BT + "） |\n"
    "| " + BT + "reviews/" + BT + " | 只读审查者的记录，原样入库：" + BT + "review-1.md" + BT + "（第一遍，通过）、复核报告（如果有）、它自己的变异脚本和记录、它复跑作者五份变异脚本的输出、它跑测试的输出、它做扫描的小脚本 |")
assert "@@" not in t
if WRITE:
    p.write_text(t, encoding="utf-8")
print("README ok", len(t.encode("utf-8")), "refused =", refused)
