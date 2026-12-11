#!/usr/bin/env python3
"""第 37 轮只读审查返修的文档补丁 f2（A）：审查结论、返修、K-076 到 K-078、H-174 到 H-184、修后重跑的读数。
用法：python3 docs-r37f2.py <检出> [--write]。数都从输出文件里读（soak-f/、rerun-f/），不手抄。"""
import json, re, statistics, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
RUN = Path("/tmp/r37-run"); RF = Path("/tmp/bot-r37-accept/rerun-f")
out = {}


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:60])
    return t.replace(old, new)


def after_line(t, startswith, new_line):
    L = t.split("\n")
    i = [k for k, l in enumerate(L) if l.startswith(startswith)]
    assert len(i) == 1, (startswith, i)
    L.insert(i[0] + 1, new_line)
    return "\n".join(L)


# ---------- 读数 ----------
soak = (RUN / "soak-f/soak.out").read_text(encoding="utf-8", errors="replace")
drv = (RUN / "soak-f/driver.out").read_text(encoding="utf-8")
data = json.loads(Path("/tmp/bot-r37-soak-f/soak-out/soak.json").read_text(encoding="utf-8"))
units = data["units_detail"]
normal = [u for u in units if u.get("kind") == "normal"]
assert len(units) == 20 and sum(1 for u in units if u.get("ok")) == 20 and "SOAK RESULT: PASS" in soak and "soak rc=0" in soak
assert "FAIL" not in soak and "没做成" not in soak and "没空下来" not in soak
f_s = sorted(float(u["fileMs"]) / 1000 for u in normal)
t_s = sorted(float(u["totalMs"]) / 1000 for u in normal)
f1 = lambda x: "%.1f" % x
starts, rots, secs = re.search(r"引擎启动 (\d+) 次；轮转 (\d+) 次；总耗时 ([\d.]+) 秒", soak).groups()
med, first, last = re.search(r"正常单元耗时中位数 ([\d.]+) 秒（前 6 个 ([\d.]+) 秒，后 6 个 ([\d.]+) 秒）", soak).groups()
warm = re.search(r"暖场：Chief ([\d.]+) 秒 回了 PONG", soak).group(1)
inter = re.findall(r"(正常退出|崩溃) （单元 (\d+)，worker 开工后 ([\d.]+) 秒）", soak)
res = re.findall(r"单元 (\d+)/20（(?:graceful-stop|crash)）：OK — 结果文件 ([\d.]+) 秒", soak)
assert len(inter) == 3 and len(res) == 3, (inter, res)
assert med == f1(statistics.median(t_s)), (med, statistics.median(t_s))
busy = "、".join(x[2] for x in inter); files_ = "、".join(x[1] for x in res)
start = re.search(r"soak start (\d\d:\d\d:\d\d)", soak).group(1)
end = re.search(r"soak rc=0 (\d\d:\d\d:\d\d)", soak).group(1)
loads = re.findall(r"负载 ([\d.]+)", drv)
assert len(loads) == 2, loads
fd = (RF / "rerun-07.driver").read_text(encoding="utf-8")
fr = re.findall(r"run (\d): rc=(\d+) (\d\d:\d\d:\d\d) (\d+) notes; (\d+) OK lines", fd)
assert len(fr) == 3 and all(r[1] == "0" and r[3] == "0" and r[4] == "3" for r in fr), fr
f_start = re.search(r"rerun start (\d\d:\d\d:\d\d)", fd).group(1); f_end = re.search(r"rerun end (\d\d:\d\d:\d\d)", fd).group(1)


def secs_between(a, b):
    ta = int(a[0:2]) * 3600 + int(a[3:5]) * 60 + int(a[6:8]); tb = int(b[0:2]) * 3600 + int(b[3:5]) * 60 + int(b[6:8])
    return tb - ta


f_secs = "、".join(str(secs_between(p, r[2])) for p, r in zip((f_start, fr[0][2], fr[1][2]), fr))
SOAKTXT = (start + "–" + end + "，负载 " + loads[0] + " 到 " + loads[-1] + "）：20/20，" + secs + " 秒；引擎启动 " + starts + " 次、轮转 " + rots + " 次；暖场 " + warm + " 秒回了 PONG；正常单元 "
           + str(len(normal)) + " 个的结果文件 " + f1(f_s[0]) + " 到 " + f1(f_s[-1]) + " 秒落盘、中位数 " + f1(statistics.median(f_s)) + " 秒；单元总耗时 " + f1(t_s[0]) + " 到 " + f1(t_s[-1])
           + " 秒、中位数 " + med + " 秒（脚本印的和用 `soak.json` 复算的一样；前一半 " + first + " 秒、后一半 " + last + " 秒）；三次中断都在 worker 开工后 " + busy
           + " 秒，结果文件在 " + files_ + " 秒落盘").replace("`", BT)
FOOTTXT = (f_start + "–" + f_end + "，同一个 home，负载 " + re.search(r"load ([\d.]+)", fd).group(1) + " 起）：3 遍都是 rc=0、没有「注意」、R1 R2 R3 全 OK，各 " + f_secs + " 秒").replace("`", BT)

# ---------- 1 已知缺陷 ----------
p = REPO / "docs/product/KNOWN-ISSUES.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "写这一轮的证据页时新增 K-075），基座", "写这一轮的证据页时新增 K-075；只读审查之后新增 K-076、K-077、当天修掉，和 K-078），基座")
K78 = ("| K-078 | `soak-20.sh` 收尾打印的「engines=」数的是本机当前用户的所有引擎，不是这一遍起的（只打印，不在 PASS 条件里） "
       "| 别的套件同时在跑时这个数不是 0，读的人会以为 20 单元漏了引擎 "
       "| 未修：这一轮只在证据页里写明。修法：只数这一遍起的引擎（launcher 的子进程；退出之后应为 0） "
       "| `work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh` 第 58–59 行；第 37 轮只读审查（`work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/reviews/review-1.md`） |").replace("`", BT)
K76 = ("| K-076 | 界面三处核对的 R3 把「没等到」说成「页面出错」：`page_wait_eval` 的「没等到」和探针自己出错退出 1 都是 1，判据先看退出码，「找不到成员 Bot」「找不到下拉」那两支走不到；"
       "同一步开设置窗等菜单只给 3 秒（第 37 轮改 K-073 时带进来的；只读审查指出） "
       "| PR #68（`3a851ca0`）：探针自己退出 1 时 `page_wait_eval` 回 125；等菜单的上限 8 秒。补了两条测试（审查者存活的变异 A3、B8）；修后入库清单第 07 步单独重跑 3 遍全 OK（`m24-criteria-residue-2026-12-11/rerun4/`） |").replace("`", BT)
K77 = ("| K-077 | 20 单元判据在「正常退出、崩溃那一步没做成」时直接结束这个单元、不起引擎，后面每个单元都报「30 秒内会话尾没加载出来」（第 37 轮改 K-070 时带进来的）；"
       "轮转前等 Chief 空下来的返回值一直没人接（基线就有）。只读审查指出 "
       "| PR #68（`3a851ca0`）：先把旧的 launcher 清掉、把引擎拉起来，再结束这个单元；轮转前的等待超时记一条。修后 20 单元重跑 20/20（`m24-criteria-residue-2026-12-11/rerun4/`） |").replace("`", BT)
assert (K78.count(" | "), K76.count(" | "), K77.count(" | ")) == (4, 2, 2), (K78.count(" | "), K76.count(" | "), K77.count(" | "))
t = after_line(t, "| K-075 |", K78)
t = after_line(t, "| K-074 |", K76)
t = after_line(t, "| K-076 |", K77)
t = after_line(t, "- 例外是 K-053：", "- 第 37 轮修掉的 K-069 到 K-077 另外经过只读审查一次（合并前，`work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/reviews/`）：审查通过；它指出的 11 条不阻塞的意见里，要动判据和测试的都改了，K-078 记下没改。重跑本身是作者做的。".replace("`", BT))
out[p] = t

# ---------- 2 PLAN ----------
p = REPO / "work/p10-product-polish/PLAN.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "第 37 轮 74 条（最大编号是 K-075）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了）和 K-075（合并前的清单里第 11、12 步测的是公开仓库的主干，未修），随每轮更新） |",
        "第 37 轮 77 条（最大编号是 K-078）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了）、K-075（合并前的清单里第 11、12 步测的是公开仓库的主干，未修），只读审查之后又新增 K-076、K-077（当天修了）和 K-078（`soak-20.sh` 打印的引擎数是全机器口径，未修），随每轮更新） |".replace("`", BT))
t = after_line(t, "- [ ] K-075（第 37 轮）",
               "- [ ] K-078（第 37 轮只读审查之后）：`soak-20.sh` 收尾打印的引擎个数是全机器口径（本机当前用户的所有引擎，不是这一遍起的）。只是读数，不在 PASS 条件里。修法：只数这一遍起的引擎\n"
               "- [x] K-076、K-077（第 37 轮只读审查指出，当天修了，`3a851ca0`）：界面核对的 R3 把「没等到」说成「页面出错」、等菜单只给 3 秒；20 单元判据在「没做成那一步」之后不起引擎、轮转前等 Chief 的结果没人接".replace("`", BT))
out[p] = t

# ---------- 3 幻觉日志 ----------
p = REPO / "docs/product/AI-HALLUCINATION-LOG.md"; t = p.read_text(encoding="utf-8"); orig = t
t = rep(t, "第 37 轮十条；", "第 37 轮十条，只读审查返修十一条；")
for cat, old, new in (("事实记错", 24, 28), ("结论下早了", 23, 25), ("判据写错", 60, 64), ("工具误用", 59, 60)):
    pat = r"(\| " + cat + r" \|[^\n]*\| )" + str(old) + r"(\s*\|)"
    assert len(re.findall(pat, t)) == 1, cat
    t = re.sub(pat, lambda m: m.group(1) + str(new) + m.group(2), t)
ROWS = [
    "| H-174 | 第 37 轮 | 事实记错 | m24 的 README 写「绿的在 green-*.txt」；其实 `green-1-first-batch.txt` 那一遍还有 2 条红（`median()` 的行为测试、`engine_pids_test` 里 `soak-20.sh` 那一项），`green-2-first-batch.txt` 才全绿 | 读的人会把 green-1 当成全绿的记录 | 只读审查（review-r37）读了入库的输出，逐个看最后一行 | README 那一句改了，写明 2 条红 | 归档「先红后绿」的输出时逐个看最后一行，不按文件名想当然 |",
    "| H-175 | 第 37 轮 | 事实记错 | PLAN 里写「变异 242 项全红」：那是四个提交上的主数相加（87 + 9 + 106 + 40），没算 `d24b0f4b` 上第一批重跑的 17 项；入库的 KILLED 行是 259 行；不同的变异是 109 项。三个数三个口径 | 读的人会以为是 242 项不同的变异 | 只读审查 | PLAN 改成「不同的变异 109 项全红…入库的 KILLED 共 259 行」 | 报变异数时写明是「不同的变异」还是「跑的次数」 |",
    "| H-176 | 第 37 轮 | 结论下早了 | 第 37 轮改了 K-069 到 K-073，五个证据页（m1、m3、m21、m22、m23）里第 36 轮写的「留到下一轮处理」没有补一句；m23 里还写着 K-073 的修法是「等到 Installed plugins 再读」——那是动手之前想的，实际修的是等「record-keeping plugin」（标题比列表先出来，等标题不够） | 读旧证据页的人以为还没修；m23 那句修法和实际对不上 | 只读审查 | 五页各补一句第 37 轮补记，m23 那句下面加了更正；这些页的 `SHA256SUMS` 重生成 | 改掉一个已知缺陷时全文搜它的编号，把所有说「未修」的地方一起改；动手之前写的修法，做完要回头核对 |",
    "| H-177 | 第 37 轮 | 判据写错 | 界面三处核对的 R3：`page_wait_eval` 的「没等到」和探针自己出错退出 1 都是 1，判据先看退出码——前提不成立时打「页面出错：」加一段空的 stderr，「找不到成员 Bot」「找不到下拉」那两支走不到。同一步开设置窗等菜单只给 3 秒（nav-dump 那一遍点了 2 秒菜单还没出来） | 结果仍是不过，不是空过；但提示错了，菜单慢的时候是假不过 | 只读审查用只输出空串的假探针试出来 | `3a851ca0`：探针自己退出 1 时回 125；等菜单的上限 8 秒；补了测试（F01 到 F05、F16 变红） | 新写一个「返回码有含义」的函数时，把每一种返回码列出来，看调用方分不分得开 |",
    "| H-178 | 第 37 轮 | 判据写错 | `soak.mjs` 改 K-070 时把「没做成」写成直接返回、不起引擎：后面每个单元都会报「30 秒内会话尾没加载出来」。轮转前等 Chief 空下来的返回值一直没人接（基线就有） | 结果仍是 FAIL，但原因写得不对 | 只读审查读脚本 | `3a851ca0`：先把旧的 launcher 清掉、把引擎拉起来，再结束这个单元；轮转前的等待超时记一条。修后 20 单元重跑 20/20 | 改「提前返回」的分支时，想清楚返回之后机器处在什么状态 |",
    "| H-179 | 第 37 轮 | 判据写错 | 测试没钉住：只读审查者自己做的 27 项变异里 5 项存活（A3 出错那一次的输出算有、B8 等不到时的那行「注意」、C4 `median` 不过滤非有限数、D4 重启没起来也不停、E3 `APP_UP=1` 挪到等就绪之后）。前三项在这一轮新写的代码边上，D4、E3 在这一轮改过的脚本里 | 这些写法被改坏时测试不会红 | 只读审查 | `3a851ca0` 各补一条测试；返修后新做的 16 项变异全红 | 新写一段判据，除了正路，把「出错、超时、空值」各想一项变异 |",
    "| H-180 | 第 37 轮 | 工具误用 | 入库的 `mutate-r37.py` 是锚点刷新之后的那一版，不是在 `9a737779` 上跑第一批的那一版（没留底）；文件头 `WAIT_R1`、`WAIT_R2` 两个常量没人用了；R06、R09 两个编号空着，当时为什么空着没有记录 | 别人照它复现不了第一批 | 只读审查 | m24 的 README 里写明；返修的新脚本把写法变了的三项写成新编号（F09、F15、F16），不改老脚本 | 变异脚本每跑一批就留一份带提交号的副本 |",
    "| H-181 | 第 37 轮 | 事实记错 | H-164 写「主工作区没变，没有留下东西」：其实空目录 `origin/` 留在了主仓里（git status 不显示空的未跟踪目录） | H-164 的善后写得比事实满 | 只读审查 `ls` 看到 | 删掉那个空目录；H-164 那一句改了 | 说「没留下东西」之前 `ls` 一眼 |",
    "| H-182 | 第 37 轮 | 事实记错 | 小错一批：验收表清单那一行两段之间少一个句号；H-167 里「4 条行为测试在实现之前就是绿的」读不通（想说的是测试是后补的） | 读的人卡住 | 只读审查 | 都改了 | 靠读：改完一句话回读 |",
    "| H-183 | 第 37 轮 | 结论下早了 | 返修提交 `3a851ca0` 之前又只跑了改到的 7 个测试文件，没跑文档守卫（2 秒的事）；全量里 2 条红：两个证据目录的 `SHA256SUMS` 没重生成（脚本改了）、验收表的 pytest 行没更新（385 应为 390）。H-167 刚写过「动了判据脚本就跑全量」 | 这一个提交单独拿出来有 2 条红（下一个提交改掉） | 自己在干净检出上跑的全量 | 下一个提交重生成清单、改 pytest 行 | 提交前把三个文档守卫也跑一遍（2 秒）；同一条教训第二次犯 |",
    "| H-184 | 第 37 轮 | 判据写错 | 返修里新加的一条测试第一次跑就红，不是实现的问题：它读的「调用次数」是另一个假探针写的计数文件（新写的假探针自己不计数） | 白跑一遍 | 跑测试看到 calls=0 | 让这个假探针自己数（写进脚本旁边的 .n 文件） | 假探针要照被替的东西的样子造，计数也一样 |",
]
prev = "| H-173 |"
for row in ROWS:
    assert row.count(" | ") == 7, row[:20]
    t = after_line(t, prev, row.replace("`", BT)); prev = row[:9]
assert t.count(chr(164)) == orig.count(chr(164))
out[p] = t

# ---------- 4 验收表 ----------
p = REPO / "docs/product/ACCEPTANCE.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "385 条全过（第 37 轮；第 36 轮是 356 条；", "390 条全过（第 37 轮只读审查返修之后；返修之前是 385 条；第 36 轮是 356 条；")
t = rep(t, "其中判定库 `verdict_library_test.py` 26 条", "其中判定库 `verdict_library_test.py` 27 条".replace("`", BT))
t = rep(t, "`soak_wait_test.py` 22 条", "`soak_wait_test.py` 24 条".replace("`", BT))
t = rep(t, "`page_wait_test.py` 16 条", "`page_wait_test.py` 18 条".replace("`", BT))
a = "其中判定库 `verdict_library_test.py` 27 条".replace("`", BT); assert t.count(a) == 1
t = rep(t, "（第 36 轮，`m22-criteria-race-fix-2026-12-10/reviews/`）。".replace("`", BT),
        "（第 36 轮，`m22-criteria-race-fix-2026-12-10/reviews/`）；第 37 轮的提交也经过只读审查一次（通过，必改 0 条、不阻塞 11 条，`m24-criteria-residue-2026-12-11/reviews/`）。".replace("`", BT))
tail = "这一遍和第 36 轮一样是作者跑的（`m24-criteria-residue-2026-12-11/`）".replace("`", BT)
t = rep(t, tail, "**只读审查返修之后又跑了一遍**（2026-12-11 " + SOAKTXT + "。这一遍也是作者跑的（`m24-criteria-residue-2026-12-11/rerun4/`）".replace("`", BT))
a = "各 40 秒上下（`m24-criteria-residue-2026-12-11/accept/`）。R1 现在要求预设卡片至少一张".replace("`", BT)
t = rep(t, a, "各 40 秒上下（`m24-criteria-residue-2026-12-11/accept/`）。只读审查返修（`3a851ca0`：R3 的「没等到」不再说成「页面出错」，等菜单的上限 8 秒）之后又单独重跑 3 遍（".replace("`", BT) + FOOTTXT + "（`m24-criteria-residue-2026-12-11/rerun4/`）。R1 现在要求预设卡片至少一张".replace("`", BT))
out[p] = t

# ---------- 5 更新说明（占位符只换新插入、新改动的行） ----------
p = REPO / "docs-public/RELEASE-NOTES.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
changed = set()
i = [k for k, l in enumerate(L) if l.strip() == "- 测试：356 条到 385 条；只读审查者那 45 项变异原来存活 10 项，现在全红。"]
assert len(i) == 1
L[i[0]] = L[i[0]][:len(L[i[0]]) - len(L[i[0]].lstrip())] + "- 测试：356 条到 390 条（只读审查返修之后；返修之前是 385 条）；只读审查者那 45 项变异原来存活 10 项，现在全红。不同的变异 109 项全红，返修之后又加 16 项，全红。"; changed.add(i[0])
i = [k for k, l in enumerate(L) if l.startswith("- **作者的更正**：AI 幻觉日志这一轮新增十条（H-164 到 H-173，共 173 条）。")]
assert len(i) == 1
L[i[0]] = L[i[0]].replace("这一轮新增十条（H-164 到 H-173，共 173 条）。", "这一轮新增二十一条（H-164 到 H-184，共 184 条；后十一条来自只读审查和返修）。"); changed.add(i[0])
i = [k for k, l in enumerate(L) if l.startswith("- **没做的**：K-072 的第 ③ 条只改了注释，行为没动、没有起引擎验证；合并后的回测见下一节（如果有）。")]
assert len(i) == 1
L[i[0]] += " 返修之后演示 3 遍没有再跑（这次没动演示用到的脚本）；K-078 没修。"; changed.add(i[0])
j = [k for k, l in enumerate(L) if l.startswith("- **只读审查（合并前）**：@@REVIEW@@")]
assert len(j) == 1
NEW = [
    "- **只读审查的返修**（`3a851ca0`）：只读审查通过，必改 0 条、不阻塞 11 条；要动判据和测试的都改了。",
    "   - 界面三处核对（入库清单第 07 步）：R3 前提不成立时以前打「页面出错」加一段空的报错——「没等到」和探针自己出错退出 1 分不开；现在分得开。开设置窗等菜单的上限 3 秒改成 8 秒（新记 K-076，当天修了）。",
    "   - 20 单元判据：「正常退出、崩溃那一步没做成」时以前不起引擎，后面每个单元都报别的原因；现在先把引擎拉起来。轮转前等 Chief 空下来的结果有人接了（新记 K-077，当天修了）。",
    "   - 审查者存活的 5 项变异各补一条测试。另记一条没修的 K-078（`soak-20.sh` 打印的引擎数是全机器口径，只是读数，不在通过条件里）。",
    "   - 修后重跑（作者）：入库清单第 07 步单独重跑 3 遍，全 OK；20 单元 20/20，" + secs + " 秒。演示 3 遍没有再跑（这次没动演示用到的脚本）。",
]
L[j[0]:j[0]] = [x.replace("`", BT) for x in NEW]
out[p] = "\n".join(l.replace(chr(164), BT) if k in changed else l for k, l in enumerate(L))

# ---------- 6 日志 ----------
p = REPO / "work/LOG.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
i = [k for k, l in enumerate(L) if l == "@@REVIEW_LOG@@"]
assert len(i) == 1
LOG = [
    "**只读审查（04:04–04:45，review-r37，审 `6a1b916f`）。** **通过**：必改 0 条、不阻塞 11 条。它核了说法对证据（逐个到入库文件里找，没有对不上的）、修复的道理（对照 DS-Bot 0.4.7 的界面包，等待的锚点都在）、8 个测试文件和 `model_check_test.sh`、文档计数、K-075 属实、不该进公开仓的东西（46 张截图看了 13 张）；自己做了 27 项变异（22 红、5 活：A3、B8、C4、D4、E3），把作者的 5 份变异脚本在 `6a1b916f` 上复跑，109 项全红。它没跑全量、没重跑任何判据、没在真界面上走第 07 步。报告原样入库：`m24-criteria-residue-2026-12-11/reviews/review-1.md`。",
    "",
    "**返修（04:46–05:12，`3a851ca0`）。** 先写测试看红（5 条，`m24…/tdd/red-8-rework.txt`），再改判据三处：`page_wait_eval` 探针自己退出 1 时回 125（「没等到」和「页面出错」分得开）；开设置窗等菜单 8 秒；`soak.mjs` 没做成那一步先把旧的 launcher 清掉、把引擎拉起来，轮转前等 Chief 的结果有人接。审查者存活的 5 项变异各补一条测试。七个测试文件 106 passed（`green-16-rework.txt`）。新写的一条测试第一次跑就红——我让它读的调用次数是另一个假探针写的（H-184）。老毛病又犯：提交之前没跑文档守卫，全量里 2 条红（两个证据目录的 `SHA256SUMS` 没重生成、验收表 pytest 行没更新；H-183），这个提交里改。",
    "",
    "**返修之后（都在 `3a851ca0` 的干净检出上，作者）。** 变异：新的一批 16 项全红（F01 到 F16）；老的五份 106 项全红、3 项锚点过期跳过（写法变了，新写法是 F09、F15、F16）。全量 pytest 2 failed, 388 passed in 212.03s（就是上面那两条）。入库清单第 07 步单独重跑 3 遍（" + FOOTTXT + "）。20 单元（" + SOAKTXT + "）。",
    "",
    "**这一轮的数（到返修为止）。** 全量 390 条（返修加了 5 条）；已知缺陷 77 条（最大 K-078；K-076、K-077 当天修了，K-075、K-078 未修）；幻觉日志 184 条；不同的变异 125 项（109 + 16），全红。",
    "",
]
L[i[0]:i[0]] = [x.replace("`", BT) for x in LOG]
out[p] = "\n".join(L)

for p, t in out.items():
    if p.name != "AI-HALLUCINATION-LOG.md":
        assert chr(164) not in t, p
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(p.name, "ok")
