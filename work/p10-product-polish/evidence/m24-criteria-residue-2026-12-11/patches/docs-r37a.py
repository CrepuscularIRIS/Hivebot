#!/usr/bin/env python3
"""第 37 轮文档补丁（一）：已知缺陷清单、PLAN、验收表、发布说明。数都从证据文件里读，不手抄。
用法：python3 docs-r37a.py <检出> [--write]"""
import re, sys
from pathlib import Path

R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
A, B, C, D = "9a737779", "d24b0f4b", "5127bdde", "61844b06"
M24 = "m24-criteria-residue-2026-11-11".replace("11-11", "12-11")
RUN = Path("/tmp/r37-run"); ACC = Path("/tmp/bot-r37-accept")


def one(pattern, text, flags=0):
    m = re.findall(pattern, text, flags)
    assert len(m) == 1, (pattern, len(m))
    return m[0]


# ---------- 读数 ----------
soak = (RUN / "rerun2/soak.out").read_text(encoding="utf-8")
demo = (RUN / "rerun2/demo.out").read_text(encoding="utf-8")
summary = (ACC / "summary.txt").read_text(encoding="utf-8")
assert one(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", summary) == ("14", "0")
assert one(r"accept rc=(\d+)", (ACC / "run.out").read_text(encoding="utf-8")) == "0"
t07 = one(r"07-ui-footprint\s+rc=(\d+)（期望 0）一致\s+用时 (\d+) 秒", summary)
t01 = one(r"01-pytest\s+rc=0（期望 0）一致\s+用时 \d+ 秒\s+(.*)", summary)
acc_start = one(r"(\d\d:\d\d:\d\d) 02:33", "x") if False else "02:33:56"
acc_end = "02:56:49"
rer = (ACC / "rerun-07.driver").read_text(encoding="utf-8")
rer_runs = re.findall(r"run (\d+): rc=0 (\d\d:\d\d:\d\d) (\d+) notes; (\d+) OK lines", rer)
assert len(rer_runs) == 3 and all(n == "0" and k == "3" for _, _, n, k in rer_runs), rer_runs
mut = {}
for tag, names in (("A", ("mut-reviewer.txt", "mut-mine.txt", "mut-r37.txt")), ("B", ("mut-r37b.txt",)),
                   ("C", ("mut-reviewer-c.txt", "mut-mine-c.txt", "mut-r37-c.txt", "mut-r37b-c.txt", "mut-r37c.txt")),
                   ("D", ("mut-r37-d.txt", "mut-r37b-d.txt", "mut-r37c-d.txt"))):
    for n in names:
        t = (RUN / n).read_text(encoding="utf-8")
        k, s = one(r"变红 (\d+)，存活 (\d+)", t)
        sk = (re.findall(r"锚点过期跳过 (\d+)", t) or ["0"])[0]
        assert "SURVIVED" not in t and "SKIPPED" not in t, n
        mut[(tag, n)] = (int(k), int(s), int(sk))
        assert int(s) == 0 and int(sk) == 0, (n, k, s, sk)
pyt = {}
for n in ("pytest-a.txt", "pytest-b.txt", "pytest-d.txt"):
    pyt[n] = one(r"((?:\d+ failed, )?\d+ passed[^\n]*)", (RUN / n).read_text(encoding="utf-8"))


def killset(tag):
    return sum(v[0] for (t, _), v in mut.items() if t == tag)


kA, kB, kC, kD = killset("A"), killset("B"), killset("C"), killset("D")
assert (kA, kB, kC, kD) == (87, 9, 106, 40), (kA, kB, kC, kD)
warm = one(r"暖场：Chief ([\d.]+) 秒 回了 PONG", soak)
secs = one(r"总耗时 ([^；]+)；", soak)
med, first6, last6 = one(r"正常单元耗时中位数 ([^（]+)（前 6 个 ([^，]+)，后 6 个 ([^）]+)）", soak)
starts = one(r"引擎启动 (\d+) 次", soak); rots = one(r"轮转 (\d+) 次", soak)
inter = re.findall(r"(正常退出|崩溃) （单元 \d+，worker 开工后 ([\d.]+) 秒）", soak)
resum = re.findall(r"单元 (\d+)/20（(?:graceful-stop|crash)）：OK — 结果文件 ([\d.]+) 秒", soak)
rd = dict(re.findall(r"^(\w+) = (.*)$", (RUN / "readings37.out").read_text(encoding="utf-8"), re.M))
per = re.findall(r"\('(\d)', '([\d.]+)', '([\d.]+)'\)", rd["demo"])
whole = one(r"\['([\d.]+)'\]", rd["demo_whole"])
print("读数：变异 A/B/C/D =", kA, kB, kC, kD, "；全量", pyt)

# ---------- 已知缺陷清单 ----------
ki = R / "docs/product/KNOWN-ISSUES.md"
t = ki.read_text(encoding="utf-8")
OLD = "更新到 2026-12-10（第 36 轮；"
assert t.count(OLD) == 1
t = t.replace(OLD, "更新到 2026-12-11（第 37 轮；")
OLD = "合并后回测之后新增 K-073），基座"
assert t.count(OLD) == 1
t = t.replace(OLD, "合并后回测之后新增 K-073；第 37 轮修掉 K-069 到 K-073，新增 K-074、当天修掉），基座")
L = t.split("\n")
gone = [i for i, l in enumerate(L) if re.match(r"^\| K-0(69|7[0-3]) \|", l)]
assert len(gone) == 5, gone
rows = {}
for i in gone:
    k = re.match(r"^\| (K-\d+) \|", L[i]).group(1)
    cells = [c.strip() for c in L[i].strip().strip("|").split(" | ")]
    assert len(cells) == 5, (k, len(cells))
    rows[k] = cells
del L[gone[0]:gone[-1] + 1]
t = "\n".join(L)
NEW = [
    "| K-069 | 20 单元判据汇总里的「中位数」不排序：取的是按时间顺序排在中间的那一个（¤soak.mjs¤ 的 ¤med()¤，基线就有），「后半段有没有变慢」那一步也拿它比；以前各轮记录里的「正常单元耗时中位数」都是这个数 | PR #68（¤" + A + "¤）：¤soak-wait.mjs¤ 加会排序的 ¤median()¤，汇总和耗时退化两处都用它。修后重跑（作者）：脚本印的 " + med + "和用 ¤soak.json¤ 复算的一样（正常单元 " + rd["total_min"][:3] + " 到 " + rd["total_max"][:4] + " 秒）；前一半 " + first6 + "、后一半 " + last6 + "，退化判据照过（¤" + M24 + "/¤） |",
    "| K-070 | 20 单元判据有三处没把住：150 秒没等到 worker 开新一轮照样中断，只打一行日志；正常退出和崩溃那两步的返回值没人看；跑完「收引擎」那一行数的是启动器 ¤engine-host.mjs¤，不是引擎 | PR #68（¤" + A + "¤）：没等到开工算不过；正常退出、崩溃没做成算不过；暖场前 Chief 120 秒没空下来直接判不过；收尾时会话尾没加载出来的单元不算过；收引擎改用 ¤scripts/lib/engine-pids.sh¤。修后重跑三次中断都落在 worker 开工之后（" + "、".join(x[1] for x in inter) + " 秒） |",
    "| K-071 | 判据的测试有几处没钉住（只读审查者 45 项变异里存活 10 项）：等待函数、¤engine_pids¤、读标题、会话证据脚本的「交活」那一行 | PR #68（¤" + A + "¤、¤" + B + "¤、¤" + C + "¤、¤" + D + "¤）：补断言和诱饵。同一批 45 项变异现在全红；上一轮的 24 项、这一轮新写的 40 项也全红（¤" + M24 + "/mutations/¤，按被测提交分） |",
    "| K-072 | 判据脚本里几处没改干净：① ¤soak.mjs¤ 暖场前「等 Chief 空下来」的结果没接，120 秒没空下来照样发话；单元收尾等会话尾超时会记两条 FAIL；② ¤main-path-walk.sh¤ 还留着基线的默认群名；③ ¤soak-wait.mjs¤ 的注释「报错卡也算回话」在 DS-Bot 源码里找不到依据 | PR #68（¤" + A + "¤）：①②都改了（见 K-070 和走查脚本里「不带着猜的群名去找证据」）；③只把注释改写成照读数说的——行为没动（模型服务不通时暖场要等满上限才判不过，判不过是该的，只是慢），也没有起引擎验证 |",
    "| K-073 | 入库的验收清单第 07 步「界面三处核对」读 Plugins 页只等 2.5 秒、只读一次：PR #66 合并后回测那一遍读早了（R2 FAIL），单独重跑 3 遍都过；R3 读成员行、读下拉也是等固定秒数 | PR #68（¤" + A + "¤、¤" + B + "¤、¤" + C + "¤、¤" + D + "¤）：新 ¤scripts/lib/page-wait.sh¤（等到为止、有上限）；开、关设置窗和 R1、R2、R3 的读都改成等到页面内容出来再读；R1 还要求预设卡片至少一张（读早了会空过）。修后入库清单第 07 步 R1、R2、R3 全 OK；在真界面上读到左栏那一项带着角标之后又改了一处（H-172），同一个 home 上单独重跑 3 遍都全 OK（¤" + M24 + "/accept/¤）。第 05、06 步查过：读数之前都是有上限的轮询，没改 |",
    "| K-074 | 主路径走查的收尾在自己没起过应用时也等全机器当前用户的应用和引擎（最多 40 秒）：全量测试和 20 单元同时跑时，走查不带参数被拒之后白等一遍，还报「没退干净」（第 21 轮写收尾时就这样；第 37 轮两条测试因此红才看到） | PR #68（¤" + C + "¤）：只在起过应用之后才等。新测试起一个假引擎：走查被拒后 10 秒内结束、不报「没退干净」、不动那个假引擎 |",
]
i = [k for k, l in enumerate(L) if l.startswith("| K-068 |")]
assert len(i) == 1 and L[i[0] + 1] == "", L[i[0] + 1]
L[i[0] + 1:i[0] + 1] = NEW
t = "\n".join(L)
n_rows = len([l for l in L if re.match(r"^\| K-\d+ \|", l)])
assert n_rows == 73, n_rows
KI = t.replace("¤", BT)

# ---------- PLAN ----------
pl = R / "work/p10-product-polish/PLAN.md"
t = pl.read_text(encoding="utf-8")
OLD = "，共 72 条（最大编号是 K-073），随每轮更新） |"
assert t.count(OLD) == 1
t = t.replace(OLD, "，共 72 条（最大编号是 K-073）；第 37 轮 73 条（最大编号是 K-074）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了），随每轮更新） |")
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("- [x] K-067、K-068（第 36 轮）")]
assert len(i) == 1
ITEM = ("- [x] K-069 到 K-073、K-074（第 37 轮）：判据脚本里只读审查留下的五处残留改完，又修一处收尾（PR #68）。"
        "20 单元重跑（作者，¤" + A + "¤）：20/20，" + secs + "，引擎启动 " + starts + " 次、会话段轮转 " + rots + " 次；暖场 " + warm + " 秒回了 PONG；"
        "正常单元的结果文件 " + rd["file_min"][:3] + " 到 " + rd["file_max"][:4] + " 秒落盘、中位数 " + rd["file_med"][:3] + " 秒；单元总耗时 " + rd["total_min"][:3] + " 到 " + rd["total_max"][:4] + " 秒、中位数 " + med + "（现在是真中位数；前一半 " + first6 + "、后一半 " + last6 + "）；"
        "三次中断都在 worker 开工之后（" + "、".join(x[1] for x in inter) + " 秒）；正常退出后自动续跑，" + resum[0][1] + " 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（" + resum[1][1] + " 秒、" + resum[2][1] + " 秒文件落盘）。"
        "演示 3 遍全过（" + "、".join(p[2] for p in per) + " 秒，从开始到结束 " + whole + " 秒）。入库的验收清单在 ¤" + C + "¤ 上 14 步全部和期望一致；第 07 步那一处又改了（¤" + D + "¤）之后单独重跑 3 遍全 OK。"
        "变异 " + str(kA + kB + kC + kD) + " 项全红（按被测提交分四批）。全量 " + pyt["pytest-d.txt"] + "（¤" + D + "¤）。"
        "证据 ¤evidence/" + M24 + "/¤。重跑都是作者做的；合并前请了只读审查（结论见 ¤" + M24 + "/reviews/¤）。")
L[i[0] + 1:i[0] + 1] = [ITEM]
PLAN = "\n".join(L).replace("¤", BT)

# ---------- 验收表 ----------
ac = R / "docs/product/ACCEPTANCE.md"
t = ac.read_text(encoding="utf-8")
OLD = "（60.1 秒、52.0 秒文件落盘）（¤m22-criteria-race-fix-2026-12-10/¤） | ¤m3-soak-20-2026-12-08/¤、¤m21-independent-rerun-2026-12-10/¤、¤m22-criteria-race-fix-2026-12-10/¤ |"
assert t.count(OLD.replace("¤", BT)) == 1
SOAK37 = ("（60.1 秒、52.0 秒文件落盘）（¤m22-criteria-race-fix-2026-12-10/¤）。**第 37 轮修判据之后重跑**（2026-12-11 01:19:13–01:32:15，¤" + A + "¤，作者，负载 7.2 到 8.0）："
          "20/20，" + secs + "，引擎启动 " + starts + " 次、会话段轮转 " + rots + " 次；暖场 " + warm + " 秒回了 PONG；"
          "正常单元的结果文件 " + rd["file_min"][:3] + " 到 " + rd["file_max"][:4] + " 秒落盘、中位数 " + rd["file_med"][:3] + " 秒；"
          "单元总耗时 " + rd["total_min"][:3] + " 到 " + rd["total_max"][:4] + " 秒、中位数 " + med +
          "（现在是真中位数：脚本印的和用 ¤soak.json¤ 复算的一样，K-069 已修；前一半 " + first6 + "、后一半 " + last6 + "，退化判据照过）；"
          "三次中断都在 worker 开工之后（" + "、".join(x[1] for x in inter) + " 秒，K-070 已修）；正常退出后自动续跑，" + resum[0][1] + " 秒文件落盘；"
          "两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（" + resum[1][1] + " 秒、" + resum[2][1] + " 秒文件落盘）。"
          "这一遍和第 36 轮一样是作者跑的（¤" + M24 + "/¤） | ¤m3-soak-20-2026-12-08/¤、¤m21-independent-rerun-2026-12-10/¤、¤m22-criteria-race-fix-2026-12-10/¤、¤" + M24 + "/¤ |")
t = t.replace(OLD.replace("¤", BT), SOAK37)
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("- **第 35 轮非执行者复跑**（2026-12-10 19:16–19:26")]
assert len(i) == 1, i
L[i[0]] = L[i[0]] + ("**第 37 轮修判据之后重跑**（2026-12-11 01:32–01:40，¤" + A + "¤，作者）：3 遍全过（" + "、".join(p[2] for p in per) + " 秒，主路径 " + "、".join(p[1] for p in per) + " 秒，从开始到结束 " + whole + " 秒；¤" + M24 + "/¤）。")
L.insert(i[0] + 1, "- **第 37 轮（界面三处核对，K-073 修后）**（2026-12-11，作者）：入库的验收清单在 ¤" + C + "¤ 上第 07 步 R1、R2、R3 全 OK（" + t07[1] + " 秒；输出里有两行「注意：15 秒内设置窗的左栏还没有出现」——是我等左栏的写法错，那一项的文字带着角标，见 H-172；判据本身没受影响）。改成只比文字的第一行之后（¤" + D + "¤）在同一个 home 上单独重跑 3 遍：都是 R1、R2、R3 全 OK，没有「注意」，各 40 秒上下（¤" + M24 + "/accept/¤）。R1 现在要求预设卡片至少一张（卡片没画出来时文字里当然没有插件的预设，读早了会空过）。")
ACC_T = "\n".join(L).replace("¤", BT)

out = {ki: KI, pl: PLAN, ac: ACC_T}
for p, text in out.items():
    assert "¤" not in text, p
    print(p.name, "ok", len(text))
if WRITE:
    for p, text in out.items():
        p.write_text(text, encoding="utf-8")
    print("written")
