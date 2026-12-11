#!/usr/bin/env python3
"""第 37 轮文档补丁（二）：发布说明、AI 幻觉日志、work/LOG.md。数从证据文件里读。
用法：python3 docs-r37b.py <检出> [--write]"""
import re, sys
from pathlib import Path

R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
A, B, C, D = "9a737779", "d24b0f4b", "5127bdde", "61844b06"
M24 = "m24-criteria-residue-2026-12-11"
RUN = Path("/tmp/r37-run"); ACC = Path("/tmp/bot-r37-accept")


def one(pattern, text, flags=0):
    m = re.findall(pattern, text, flags)
    assert len(m) == 1, (pattern, len(m))
    return m[0]


rd = dict(re.findall(r"^(\w+) = (.*)$", (RUN / "readings37.out").read_text(encoding="utf-8"), re.M))
per = re.findall(r"\('(\d)', '([\d.]+)', '([\d.]+)'\)", rd["demo"])
whole = one(r"\['([\d.]+)'\]", rd["demo_whole"])
soak = (RUN / "rerun2/soak.out").read_text(encoding="utf-8")
med, first6, last6 = one(r"正常单元耗时中位数 ([^（]+)（前 6 个 ([^，]+)，后 6 个 ([^）]+)）", soak)
secs = one(r"总耗时 ([^；]+)；", soak)
warm = one(r"暖场：Chief ([\d.]+) 秒 回了 PONG", soak)
starts = one(r"引擎启动 (\d+) 次", soak); rots = one(r"轮转 (\d+) 次", soak)
inter = re.findall(r"(正常退出|崩溃) （单元 \d+，worker 开工后 ([\d.]+) 秒）", soak)
resum = re.findall(r"单元 (\d+)/20（(?:graceful-stop|crash)）：OK — 结果文件 ([\d.]+) 秒", soak)
summary = (ACC / "summary.txt").read_text(encoding="utf-8")
t07 = one(r"07-ui-footprint\s+rc=(\d+)（期望 0）一致\s+用时 (\d+) 秒", summary)
pyt_d = one(r"((?:\d+ failed, )?\d+ passed[^\n]*)", (RUN / "pytest-d.txt").read_text(encoding="utf-8"))

# ---------- 发布说明 ----------
rn = R / "docs-public/RELEASE-NOTES.md"
t = rn.read_text(encoding="utf-8")
HEAD = "## 2026-12-10 · 修掉两处会让判据误报的竞态：20 单元的暖场、主路径建群后读群名"
assert t.count(HEAD) == 1 and t.startswith(HEAD)
SEC = """## 2026-12-11 · 判据里只读审查留下的五处残留改完，又修一处收尾；入库的验收清单 14 步全过

- **我们的（判据）**：上一节留下的 K-069 到 K-073 都改了（PR #68）；产品代码、安装器、教程没动。
  - 20 单元判据：汇总和「后半段有没有变慢」现在用的是真中位数；中断单元必须等到 worker 真开了工，150 秒没等到算不过；正常退出、崩溃那两步没做成算不过；暖场前 Chief 120 秒没空下来直接判不过；收引擎数的是引擎不是启动器。
  - 主路径走查：没读到新群名就停，不带着猜的群名去找证据；收尾只在这个脚本起过应用之后才等（新记 K-074：以前等的是全机器的引擎，别的套件同时在跑时白等 40 秒、还报「没退干净」）。
  - 界面三处核对（验收清单第 07 步）：开、关设置窗和 R1、R2、R3 的读都改成等到页面内容出来再读，有上限；R1 还要求预设卡片至少一张——卡片没画出来的时候「文字里没有插件的预设」这句话不算数。
  - 测试：356 条到 385 条；只读审查者那 45 项变异原来存活 10 项，现在全红。
- **重跑**（作者）：20 单元在 ¤""" + A + """¤ 上 20/20，""" + secs + """，引擎启动 """ + starts + """ 次、会话段轮转 """ + rots + """ 次；暖场 """ + warm + """ 秒回了 PONG；正常单元的结果文件 """ + rd["file_min"][:3] + """ 到 """ + rd["file_max"][:4] + """ 秒落盘、中位数 """ + rd["file_med"][:3] + """ 秒；单元总耗时 """ + rd["total_min"][:3] + """ 到 """ + rd["total_max"][:4] + """ 秒、中位数 """ + med + """（前一半 """ + first6 + """、后一半 """ + last6 + """）；三次中断都在 worker 开工之后（""" + "、".join(x[1] for x in inter) + """ 秒）；正常退出后自动续跑，""" + resum[0][1] + """ 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（""" + resum[1][1] + """ 秒、""" + resum[2][1] + """ 秒文件落盘）。演示 3 遍全过（""" + "、".join(p[2] for p in per) + """ 秒，从开始到结束 """ + whole + """ 秒）。入库的验收清单在 ¤""" + C + """¤ 上 14 步全部和期望一致（第 07 步那一处后来又改了一下，见下面「作者的更正」；改后那个提交 ¤""" + D + """¤ 上，第 07 步单独重跑 3 遍全 OK，全量 """ + pyt_d + """）。
- **证据**：¤work/p10-product-polish/evidence/""" + M24 + """/¤（先写测试看红的输出、四批变异记录、重跑的输出和截图、入库清单 14 步的输出和截图、真界面上读到的钮的文字）。
- **作者的更正**：AI 幻觉日志这一轮新增九条（H-164 到 H-172，共 172 条）。要紧的两条都在界面核对上：第一版等的是左栏就有的「Agent presets」，设置窗一开它就在，等于没等——而 R1 读早了会空过；第二版等左栏的「Team」，没去真界面上读，那一项的文字带着角标，15 秒永远等不到（判据没受影响，只是每遍多等 30 秒、多打两行「注意」）。另有：一个提交之前没跑全量，提交之后才看到一条守卫测试红；一次清 ¤__pycache__¤ 把仓库里跟踪着的三个 .pyc 也删了（当场还原）。
- **只读审查（合并前）**：@@REVIEW@@
- **对你的影响**：安装和使用不受影响。验收记录里的 20 单元、演示 3 遍、入库清单都重跑过一遍（仍是作者跑的）。
- **没做的**：K-072 的第 ③ 条只改了注释，行为没动、没有起引擎验证；合并后的回测见下一节（如果有）。

"""
t = SEC + t
RN = t.replace("¤", BT)

# ---------- AI 幻觉日志 ----------
hl = R / "docs/product/AI-HALLUCINATION-LOG.md"
t = hl.read_text(encoding="utf-8")
orig = t
OLD = "本表覆盖到 2026-12-10 夜里（"
assert t.count(OLD) == 1
t = t.replace(OLD, "本表覆盖到 2026-12-11 凌晨（")
OLD = "第 36 轮五条，返修四条；"
assert t.count(OLD) == 1
t = t.replace(OLD, "第 36 轮五条，返修四条；第 37 轮九条；")
ROWS = [
    "| H-164 | 第 37 轮 | 工具误用 | ¤git worktree add -q -b p10-r37-criteria-residue origin/main¤，漏了路径参数 | worktree 被建到主仓里的 ¤origin/main¤ 目录 | 建完看 ¤git worktree list¤ 发现 | ¤git worktree move¤ 挪到 ¤/tmp/bot-wt/r37¤；主工作区没变，没有留下东西 | 建 worktree 时路径参数写在最后，建完看一眼 list |",
    "| H-165 | 第 37 轮 | 判据写错 | K-073 的第一版（¤" + A + "¤）让界面核对读 R1 之前等「Agent presets」这几个字出现 | 左栏里一直有这几个字，设置窗一开就等到了，等于没等。而 R1 判的是「预设页的文字里没有插件的预设」——卡片还没画出来的时候文字里当然没有插件，读早了会空过；原来固定的 3 秒虽然不可靠，多数时候倒真等到了 | 读上一轮留下的预设页截图（m23 的 ¤01-agent-presets.png¤），看到左栏就有这四个字 | 等的内容改成卡片上的「New task default」；R1 还要求带「Set as new task default」的卡片至少一张；加了行为测试（把 case 那段抽出来，喂三种 R1） | 等某一串字之前，先看它在页面的哪些地方出现 |",
    "| H-166 | 第 37 轮 | 工具误用 | 开、关设置窗的三条等待，表达式内外都写成了双引号（¤fix-c5.py¤ 第一版） | bash 会把它切碎，JS 里的字符串都成了裸标识符；找子串的写法检查查不出来（子串都在） | 把改完的那几行打印出来回读时看到 | 表达式放在 bash 的双引号里时 JS 用单引号；测试改成让 bash 自己解析引号，再交给 node 配一个假的 document 求值（¤page_wait_test.py¤） | 写进 shell 的 JS 要回读打印出来的那一行，不能只看补丁脚本 |",
    "| H-167 | 第 37 轮 | 结论下早了 | 提交 ¤" + A + "¤ 之前只跑了改到的 6 个测试文件和 4 个守卫文件；「先写测试」也有三处走了样：page-wait 的库先写、测试后写（4 条行为测试在实现之前就是绿的），soak-20.sh 收引擎那一行、走查脚本删默认群名这两处实现先于测试落地 | 全量里 ¤xvfb_reap_test.py¤ 有一条钉着界面核对的守卫顺序：它现在有两道库守卫，测 xvfb 那一道时先撞上了 page-wait 的。提交之后在干净检出上跑全量才红（3 条，另两条是 K-074） | 自己在干净检出上跑的那一遍全量（和 20 单元同时跑） | 测试夹具改成「别的库原样给它」；两处没有单独红的实现靠变异检查补（18 项全红） | 动了判据脚本就跑全量，或者至少把引用这个脚本的测试都跑一遍；测试和实现谁先谁后，写完当场记下来 |",
    "| H-168 | 第 37 轮 | 工具误用 | 这一批补丁脚本和测试助手的小错十来处：参数解析把 ¤--write¤ 当成检出路径；把反斜杠 n 换成真换行，弄坏了 ¤printf¤；两处引号配错；锚点按两行的 case 写的（实际写在一行）；测试助手把多行的 stderr 当一行比、忘了设 ¤PW_LIB¤、环境变量传了整数、起 node 时多传了一个 ¤--¤（桩里取到的表达式是「--」）、桩的「名字相近」一组里放了被测的名字、带角标那一组的反斜杠少写了一层、关设置窗那条的断言方向反了两次；还有一次修订一路删到文件末尾，删掉了后面两条测试；写这份日志的补丁（¤docs-r37b.py¤）先整篇替换占位符，把历史行 H-141、H-162 里写着占位符本身的那两行换坏了（格子数不对）；改成只换新插入的行以后，替换式又吃掉了行首的一个反引号，另一处占位符写成了三重、换出来多一个反引号 | 都在干跑、回读、收集数（385 变 383）、重跑和表格形状测试（¤product_docs_tables_test¤）时拦下，没有进提交 | 同左 | 逐个改掉；补丁链（¤fix-t6.py¤ 到 ¤fix-t6l.py¤）原样留着 | 改测试之后看一眼收集到的条数；补丁脚本先干跑 |",
    "| H-169 | 第 37 轮 | 误操作 | 在整个检出里 ¤find . -name __pycache__ -prune -exec rm -rf {} +¤ | 仓库里跟踪着的 ¤.claude/hooks/__pycache__/¤ 下三个 .pyc 也被删了 | ¤git status¤ 里出现三个 D | ¤git checkout¤ 还原，没有进提交，没有别的副作用 | 清 ¤__pycache__¤ 只清证据目录和 scripts/tests；删之前先看 ¤git ls-files¤ 里有没有 |",
    "| H-170 | 第 37 轮 | 判据写错 | 主路径走查的收尾（第 21 轮写的）在自己没起过应用时也等全机器当前用户的应用和引擎，最多 40 秒 | 全量测试和 20 单元同时跑时，走查不带参数被拒之后白等一遍、报「没退干净」，¤verdict_library_test.py¤ 两条因此红 | 那一遍全量的失败输出 | 只在起过应用之后才等；加了一条起假引擎的测试（K-074） | 判据脚本的收尾只管自己起的进程 |",
    "| H-171 | 第 37 轮 | 工具误用 | 在 run_code 的模板串里写 bash 的 ¤{…}¤ 和反引号，整段程序没跑就报语法错（这一轮 6 次） | JS 把 ¤{¤ 当插值、把反引号当字符串结尾 | 每次都是当场报错，零副作用 | 换一种写法，或者先写占位符再替换 | 要写进 shell 的文本里有这两样时，先换成占位符 |",
    "| H-172 | 第 37 轮 | 判据写错 | K-073 第二版（¤" + C + "¤）等设置窗的左栏：要求那一项的文字整个就是「Team」 | 真界面上它的 innerText 是「Team」加换行加角标「2」——照着截图想当然，没去读。15 秒永远等不到：R1、R3 照常判、照常过，但每遍多等 30 秒、多打两行「注意」 | 读入库清单第 07 步的输出，看到两行「注意：15 秒内设置窗的左栏还没有出现」；在同一个 home 上把可见的钮的文字倒出来才看清 | 改成只比文字的第一行（¤" + D + "¤）；桩里加「名字加换行加角标」的一组；同一个 home 上单独重跑 3 遍，没有「注意」，各 40 秒上下 | 等界面上的某一串字，先在真界面上把它读出来 |",
]
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("| H-163 |")]
assert len(i) == 1 and L[i[0] + 1] == "", L[i[0] + 1]
# 只换新插进来的这几行：历史行里写着占位符「¤」本身（H-141、H-162），整篇替换会把它们换成反引号、把格子切坏
L[i[0] + 1:i[0] + 1] = [r.replace("¤{", "¤" + chr(36) + "{").replace("¤", BT) for r in ROWS]
t = "\n".join(L)
# 分类计数：按主表里各类的实际行数改
rows_all = [l for l in t.split("\n") if re.match(r"^\| H-\d+ \|", l)]
cats = {}
for l in rows_all:
    c = l.split(" | ")[2].strip()
    cats[c] = cats.get(c, 0) + 1
assert len(rows_all) == 172, len(rows_all)
for c, n in (("事实记错", 23), ("结论下早了", 23), ("判据写错", 60), ("工具误用", 59), ("误操作", 7)):
    assert cats[c] == n, (c, cats.get(c), n)
    OLD = "\n| " + c + " | "
    k = [j for j, l in enumerate(t.split("\n")) if l.startswith(OLD.strip("\n")) and l.rstrip().endswith("|") and "本表条数" not in l]
    line = t.split("\n")[k[0]]
    new = re.sub(r"\| (\d+) \|\s*$", "| " + str(n) + " |", line)
    assert new != line or line.rstrip().endswith("| " + str(n) + " |"), line[-30:]
    t = t.replace(line + "\n", new + "\n", 1)
HL = t
# 历史行必须一字不动（只改了版本行和分类计数那四行）
new_lines = set(t.split("\n"))
changed = {a[:12] for a in orig.split("\n") if a not in new_lines}   # 应该只剩版本行和分类计数的四行
assert all(c.startswith(("> **版本行**", "| 事实记错", "| 结论下早了", "| 判据写错", "| 工具误用", "| 误操作")) for c in changed), changed

# ---------- work/LOG.md ----------
lg = R / "work/LOG.md"
t = lg.read_text(encoding="utf-8")
assert "第 37 轮：" not in t
ENTRY = """

## 2026-12-11 第 37 轮：判据里只读审查留下的五处残留改完（K-069 到 K-073），又修一处收尾（K-074）；20 单元、演示 3 遍、入库清单重跑都过（PR #68；证据 m24）

**做了什么（01:10–03:20，分支 ¤p10-r37-criteria-residue¤）。** 四个代码提交：¤""" + A + """¤（K-069：¤soak-wait.mjs¤ 加会排序的 ¤median()¤，汇总和耗时退化都用它；K-070：中断单元必须等到 worker 开工、正常退出和崩溃没做成算不过、暖场前 Chief 没空下来直接判不过、收引擎用 ¤engine_pids¤；K-072：暖场 ¤waitQuiet¤ 的返回值有人接、走查脚本删掉默认群名；K-073 第一版：新 ¤scripts/lib/page-wait.sh¤，界面核对 R1、R2 读之前先等）；¤""" + B + """¤（K-073：R3 读成员行、读下拉、读选项改成等到有再读，¤page_wait_eval¤）；¤""" + C + """¤（开关设置窗等到为止；R1 等预设卡片、卡片至少一张；R2 等我们那一行；K-074 走查的收尾只在起过应用之后才等）；¤""" + D + """¤（等左栏的 Team 改成只比文字的第一行——真界面上它带着角标）。产品代码、安装器、教程没动。

**测试与变异。** 全量 356 条到 385 条（¤soak_wait_test.py¤ 22、¤page_wait_test.py¤ 16、¤verdict_library_test.py¤ 26、¤mp_group_title_test.py¤ 7、¤main_path_evidence_test.py¤ 22、¤verdict_rerun_findings_test.py¤ 5、¤engine_pids_test.py¤ 3）。先红的输出在 ¤m24/tdd/¤（¤red-1¤ 到 ¤red-7¤）；有三处实现先于测试落地、没有单独红（H-167），靠变异补。变异 109 项，按被测提交分四批跑，全红：在 ¤""" + A + """¤ 上 87 项（审查者的 45、上一轮的 24、这一轮第一批 18），¤""" + B + """¤ 上 9 项，¤""" + C + """¤ 上 106 项，¤""" + D + """¤ 上 40 项（¤m24/mutations/¤）。全量测试的输出也留着：¤""" + A + """¤ 上 3 条红（一条守卫顺序、两条是 K-074）、¤""" + B + """¤ 上 1 条红、¤""" + D + """¤ 上 385 条全过。

**重跑（作者）。** 20 单元在 ¤""" + A + """¤ 上（01:19:13–01:32:15，负载 7.2 到 8.0）：20/20，""" + secs + """，引擎启动 """ + starts + """ 次、会话段轮转 """ + rots + """ 次；暖场 """ + warm + """ 秒回了 PONG；正常单元的结果文件 """ + rd["file_min"][:3] + """ 到 """ + rd["file_max"][:4] + """ 秒落盘、中位数 """ + rd["file_med"][:3] + """ 秒；单元总耗时 """ + rd["total_min"][:3] + """ 到 """ + rd["total_max"][:4] + """ 秒、中位数 """ + med + """（脚本印的和用 ¤soak.json¤ 复算的一样；前一半 """ + first6 + """、后一半 """ + last6 + """）；三次中断都在 worker 开工之后（""" + "、".join(x[1] for x in inter) + """ 秒）；正常退出后自动续跑，""" + resum[0][1] + """ 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（""" + resum[1][1] + """ 秒、""" + resum[2][1] + """ 秒文件落盘）。演示 3 遍全过（01:32–01:40；""" + "、".join(p[2] for p in per) + """ 秒，从开始到结束 """ + whole + """ 秒）。

**入库的验收清单（02:33:56–02:56:49，¤""" + C + """¤ 的干净检出）。** 14 步全部和期望一致，¤accept rc=0¤；01 全量 385 条；07 界面三处核对 PASS（""" + t07[1] + """ 秒）；11 干净安装 PASS；12 演示 PASS。结束时 app=0 engines=0 Xvfb :96=0。

**第 07 步的那两行「注意」。** 那一遍第 07 步的输出里有两行「注意：15 秒内设置窗的左栏（Team 那一项）还没有出现」：我等左栏的写法要求那一项的文字整个就是「Team」，真界面上是「Team」加换行加角标「2」（在同一个 home 上把可见的钮的文字倒出来读到的，¤m24/probe/nav-dump.txt¤）。R1、R3 照常判、照常过，但每遍多等 30 秒。改成只比第一行（¤""" + D + """¤）之后，在同一个 home 上单独重跑 3 遍：rc=0、没有「注意」、R1 R2 R3 全 OK，各 40 秒上下（¤m24/accept/rerun-07-*/¤）。记成 H-172。

@@REVIEW_LOG@@
"""
ENTRY = ENTRY.replace("¤¤¤{", "¤" + chr(36) + "{").replace("¤", BT)
assert t.endswith("\n")
LOG = t + ENTRY.lstrip("\n")

out = {rn: RN, hl: HL, lg: LOG}
for p, text in out.items():
    if p == hl:
        assert text.count(chr(164)) == orig.count(chr(164)), "历史行里的占位符被动了"
    else:
        assert "¤" not in text, p
    print(p.name, "ok", len(text))
if WRITE:
    for p, text in out.items():
        p.write_text(text, encoding="utf-8")
    print("written")
