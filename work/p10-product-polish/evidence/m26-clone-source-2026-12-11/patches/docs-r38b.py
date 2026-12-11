#!/usr/bin/env python3
"""m26 的 README：补上返修这一段（第 38 轮只读审查之后）。数从 /tmp/r38-run/m26b-facts.json 读（mk26facts-b.py 从入库的输出文件里取的）。
用法：python3 docs-r38b.py <检出> [--write]     不带 --write 是干跑：只报告锚点和行数，不写。
锚点对不上（对上 0 处或多处）直接断言失败——按内容找，不按行号。复核的结论留成 @@RECHECK@@、返修那一遍的截图留成 @@SHOTS2@@，等看过再填（docs-r38d.py）。"""
import datetime
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
D = REPO / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
P = D / "README.md"
F = json.loads(Path("/tmp/r38-run/m26b-facts.json").read_text(encoding="utf-8"))
s = P.read_text(encoding="utf-8")
END = datetime.datetime.now().strftime("%H:%M")
H8 = F["mut_head"]
CK = F["checkout"]
log = []


def sub1(text, a, b, what):
    n = text.count(a)
    assert n == 1, (what, "锚点对上 %d 处，应 1 处" % n)
    log.append("改：" + what)
    return text.replace(a, b)


def line1(text, prefix, what):
    hit = [l for l in text.split("\n") if l.startswith(prefix)]
    assert len(hit) == 1, (what, "以这一行开头的有 %d 行，应 1 行" % len(hit))
    return hit[0]


def before(text, header, new, what):
    return sub1(text, "\n" + header + "\n", "\n" + new.rstrip("\n") + "\n\n" + header + "\n", what)


tot = F["mut_total"]; a = F["mut_a"]; b = F["mut_b"]; c = F["mut_c"]
assert c[2] == 0 and c[3] == 0 and tot[2] == 0, (tot, a, b, c)
assert F["pytest_rc"] == 0 and F["acc_same"] == [14, 0] and F["leak_files"] == [], (F["pytest_rc"], F["acc_same"], F["leak_files"])
assert [int(x) for x in F["soak_units"][:2]] == [20, 20] and F["soak_result"] == "SOAK RESULT: PASS", (F["soak_units"], F["soak_result"])
stale = F["mut_skipped"]
OLD = {"A02": "带着令牌的地址照写", "A03": "本地路径照写", "A04": "地址一律写成「本地检出」", "A08": "scp 写法的地址被当成路径",
       "C04": "汇总里原样写 clone 的地址", "C05": "汇总里照写带着令牌的地址", "C06": "汇总里照写本地的路径", "C07": "scp 写法的地址在汇总里被当成路径",
       "C08": "汇总里不写 clone 的来源", "E03": "收之前数不到也不出「注意」", "E04": "「注意」的条件反了",
       "R01": "带令牌的那一支排到地址原样的后面", "R02": "带令牌的那一支只剩 https", "R04": "结论行写地址不写来源", "R10": "汇总里照写本地的路径",
       "R11": "带令牌的那一支只剩 https", "R16": "带「注意」的那一行只剩两个字"}
REDO = {"A02": "N01、N02", "A03": "N06", "A04": "N14、N32", "A08": "N07", "C04": "N29", "C05": "N01、N02", "C06": "N31", "C07": "N07、N31", "C08": "N30",
        "E03": "N35", "E04": "N34", "R01": "N38", "R02": "N02", "R04": "N16", "R10": "N31", "R11": "N02", "R16": "N39"}
assert sorted(stale) == sorted(REDO), (sorted(stale), sorted(REDO))
hd = F["h_driver"]
assert len(hd) == 10, hd            # 起跑、变异、开场判据的变异、全量三行、全量那一段、清单、20 单元、结束时
t0 = F["t0"]
t = [F["t_mut"], F["t_full"], F["t_acc"], F["t_soak"]]      # 变异、全量、清单、20 单元四段结束的时刻
same = "和期望一致的步骤 %s、不一致的步骤 %s" % tuple(F["acc_same"])
sents = "；".join(F["inter"])
items = [l.split(None, 2) for l in F["new_items"]]
assert len(items) == 39 and all(x[0] == "KILLED" for x in items), (len(items), [x for x in items if x[0] != "KILLED"][:3])
newtab = "\n".join("| %s | %s | 变红（测试不过） |" % (x[1], x[2]) for x in items)
a3 = [l.split(None, 2) for l in F['a3mut_lines']]
assert len(a3) == F['a3mut'][0] == 4 and all(x[0] == "KILLED" for x in a3) and F['a3mut'][2] == F['a3mut'][3] == 0, a3
a3tab = "\n".join("| %s | %s | 变红（测试不过） |" % (x[1], x[2]) for x in a3)
pm = F['prev']['mut_total']; psu = F['prev']['soak_units']; pas = F['prev']['acc_same']
stale_tab = "\n".join("| %s | %s | %s |" % (k, OLD[k], REDO[k]) for k in stale)
NAME = {"01-pytest": "01 pytest", "02-fresh-boot": "02 fresh-boot", "02b-settle": "02b 安顿", "03-startup-timing": "03 启动时序",
        "04-exit-code-4": "04 退出码 4", "04b-settle": "04b 安顿", "05-crash-recovery": "05 崩溃恢复", "06-idle-look": "06 空闲观感",
        "07-ui-footprint": "07 界面三处核对", "08-fresh-boot-fi": "08 fresh-boot（故障注入用的 home）", "09-provision": "09 provision（故障注入用的 home）",
        "10-fault-injection": "10 故障注入", "11-clean-install-walk": "11 干净安装实走", "12-demo": "12 演示"}
rows = []
for name, rc, verdict, secs, note in F["rows"]:
    short = name.split(" ")[0]
    if short == "01-pytest":
        mid = F["py_acc"]
    elif short == "03-startup-timing":
        mid = "第一个 page %.2f 秒；团队窗口页 %.2f 秒（相差 %.2f 秒）" % (F["t_first_page"], F["t_team_page"], F["t_team_page"] - F["t_first_page"])
    elif short == "05-crash-recovery":
        mid = "PASS（点 Continue 后 %s 秒结果文件落盘）" % F["c5"]
    elif short == "07-ui-footprint":
        mid = "PASS（输出里「注意」%d 行；预设页带「Set as new task default」的卡片 %s 张）" % (F["foot_note"], F["r1"])
    elif short == "10-fault-injection":
        mid = "PASS（%s 项通过）" % F["fi"]
    elif short == "11-clean-install-walk":
        mid = "PASS（" + F["w_times"].replace("TIMES ", "").split("（")[0].rstrip() + "；clone 来源：本地检出；克隆到的提交 " + F["acc_check"][0].split("克隆到的提交：")[1].split("；")[0] + "）"
    elif short == "12-demo":
        mid = "PASS × 1（这一遍合计 %s 秒，其中主路径 %s 秒；clone %s 秒；克隆到的提交 %s；从开始到结束 %s 秒）" % (
            F["d_run"], F["d_main"], F["d_clone_s"], F["d_sha"], F["d_from"])
    else:
        mid = "rc=%s（期望 %s）%s" % (rc, rc, verdict)
    rows.append("| %s | %s | %s 秒 |" % (NAME.get(short, short), mid, secs))
acc_t = [l.split()[-1] for l in F["acc_driver"] if "起跑时" in l][0] + " 到 " + [l.split()[-1] for l in F["acc_driver"] if "跑完后" in l][0]
sh = F["acc_check"][0].split("克隆到的提交：")[1].split("；")[0]
assert H8.startswith(sh), (H8, sh)

FILES = f"""返修改的（提交 `bbcce844` 到 `b5a91a57`；都是只读审查者的笔记里指出和顺带查出来的，见 reviews/README.md）：

| 文件 | 改法 |
|---|---|
| scripts/lib/`clone-source.sh`（新） | `clone_kind <地址>`：输出里怎么称呼 clone 的地址，只留这一份判断——地址原样（http、https、git、ssh 开头，不带用户名或令牌，后面没有 ? 或 #；scp 的写法）；本地检出；地址（带着用户名或令牌，不写）；地址（后面带着 ? 或 #，不写）。`clone_failed_note <退出码> <说法>`：clone 失败、而地址不进输出时，用它代替 git 的报错 |
| m1-clean-install-2026-12-09/scripts/`ac1-lib.sh` | 取这一个库，两个函数都要认，取不到退出 2 |
| m1-clean-install-2026-12-09/scripts/`ac1-walk.sh` | 自己那份判断删掉，改从库取；clone 失败而地址不进输出时，不收 git 的报错（里面带着路径、查询串里的令牌），改收一句；地址本来就可以写时报错照收 |
| scripts/demo/`demo-run.sh` | 同上。以前 D1 那一行原样写 clone 的地址——清单把被测的检出交给它之后，第 12 步的输出里就是本机的路径（就是上一批 rerun-accept/out/12-demo.txt 里那一行）；git 的报错也收进文件，失败时结论那一行引得到它 |
| m15-wait-window-2026-12-09/scripts/`accept.sh` | 自己那份判断删掉，改从库取；结尾自己核对第 11、12 步克隆到的提交（各自最后一行 RESULT 里的 repo）是不是被测的提交：对不上，每一步多算一步不一致；没读到只说一声，不重复算；设了 `ACCEPT_CLONE_URL` 时不比。这几行加在「结束时」之前（读汇总的脚本取最后两行） |
| m3-soak-20-2026-12-08/scripts/`soak-20.sh` | 收之前没数到这一遍的引擎时，两行 RESULT 的后面也带上那句话（以前只在上面另起一行，只看结论行的人看不到）；不进 PASS 条件 |
| scripts/tests/`clone_source_test.py`（8 → 25 条） | 库 4 条（18 种地址逐个认、失败那一句、被点进去只定义函数、三份脚本从库取且自己不留判断）；走查多 3 条（本地路径 clone 失败、查询串里的令牌、地址可以写时报错照收），「地址原样或带着令牌」那条改成把 18 种地址都过一遍（每一种都核对 clone 的命令是把地址当单独一个参数传的）；演示 6 条（默认地址、带空格的检出、带着令牌或查询串的地址不写、本地路径 clone 失败、地址可以写时报错照收、查询串里的令牌）；清单多 4 条（自己核对、测了别的提交要多算、没读到不多算、这几行在汇总最后两行之前），带令牌的那条换成 http 地址、查询串那条新加 |
| scripts/tests/`engine_pids_test.py`（4 → 5 条） | 多 1 条：名字以 DSH_HOME 结尾的另一个变量（真引擎的环境里有 `DS_BOT_USER_DSH_HOME`）排在前面也不算 |
| scripts/tests/`verdict_rerun_findings_test.py`（7 → 8 条） | 多 1 条（RESULT 行带话的静态断言）、改 3 条（演示 D1 那一行不写地址；两条行为测试多断言结论行带不带话） |
| scripts/`fresh_boot_evidence.py`（重跑清单时改的，`fa85326b`） | `judge_a3`：首条人类消息之前 Chief 开过场（有文字的一条 assistant 消息）之后，再出现带「chief of staff」的消息不判 FAIL，交给「kickoff relay 之后先于人开口」的第二锚；之前没有开过场的仍是 FAIL。只带工具调用、没有文字的 assistant 消息不算开场 |
| scripts/tests/`fresh_boot_evidence_test.py`（63 → 66 条） | 多 3 条：回答里带人格字样不算迟到的开场；人先说话、第一句回答才带人格字样仍是 FAIL；人之前只有一条没有文字的 assistant 消息不算开过场 |
"""

MUT = f"""### 返修之后（{H8} 的干净检出 {CK} 上；`patches/mutate-r38b.py`）

四批，共 {tot[0]} 项，变红 {tot[1]} 项，存活 {tot[2]} 项，跳过 {tot[3]} 项。基线 {F["mut_base"]}。

| 批 | 项数 | 变红 | 存活 | 跳过 | 说明 |
|---|---|---|---|---|---|
| A 老批·作者 27 项，原样重跑 | {a[0]} | {a[1]} | {a[2]} | {a[3]} | 上面那张表的清单，锚点一个字没改（M00 换成了下面的对照）。锚点对不上的 {a[3]} 项是写法变了：判断挪进了库，或者那一行换成了别的写法 |
| B 老批·只读审查者 21 项，原样重跑 | {b[0]} | {b[1]} | {b[2]} | {b[3]} | 它两批的清单（reviews/mutate-review.py、mutate-review-b.py），锚点一个字没改。它存活的 3 项：R12 现在变红（测试补了名字以 DSH_HOME 结尾的另一个变量）；R02、R11 的写法变了，跳过 |
| C 新批·返修之后的写法 | {c[0]} | {c[1]} | {c[2]} | {c[3]} | N01 到 N39：跳过的老项按现在的写法重做，再加返修新带来的几处。脚本自己定退出码：这一批有存活或跳过就是 1 |
| D 对照 | 1 | 1 | 0 | 0 | R00：六个脚本还原成 `61fb02bc`、删掉 clone-source.sh（返修都没有），{F["mut_r00_tail"]} |

跳过的 {len(stale)} 项和它们重做的新编号（老项原样重跑时跳过，不算「还守着」；要看重做的那些变不变红）：

| 老项 | 它改的是什么 | 重做 |
|---|---|---|
{stale_tab}

新批 39 项，都变红：

| 编号 | 改了什么 | 结果 |
|---|---|---|
{newtab}

### 开场判据（A3）的变异（同一个检出上；`patches/mutate-a3.py`）

{F["a3mut"][0]} 项，都变红；基线 66 passed。只改 `judge_a3` 的判定，改完按字节还原：

| 编号 | 改了什么 | 结果 |
|---|---|---|
{a3tab}
"""

RERUN = f"""**第二批跑了三遍。** 第一遍在 `8bbd5bc7` 上：被测提交自己带着一条红的全量（m26 的 SHA256SUMS 漏了 reviews/），清单起到第 1 步就停了，数不用（rerun-stopped-1/）。第二遍在 `e1de334c` 上，四段都跑完了（rerun-2-prev-driver.out、mutations/on-e1de334c-*、rerun-accept-2-prev/、rerun-soak-2-prev/）：变异 {pm[0]} 项变红 {pm[1]}、存活 {pm[2]}、跳过 {pm[3]}；全量 {F["prev"]["pytest"]}；{F["prev"]["mc"]}；20 单元 {psu[1]}/{psu[0]}、{F["prev"]["soak_result"]}；入库的清单 {pas[0]} 步一致、{pas[1]} 步不一致——第 8 步「{F["prev"]["acc_08"]}」，{F["prev"]["acc_evid"]}，第 10 步因此没有跑。查下来是开场判据的假 FAIL，不是产品的问题（K-080）：Chief 的开场（12:43:29，「你好！我是 Chief，你的首席管家 Bot」）比首条人类消息（12:43:31）早 2 秒，只是没有 "chief of staff" 字样；剧本重启引擎后用英语问它「who are you」，它答 "I'm Chief, your Chief of Staff Bot"——旧判据把首条人类消息之后第一句带人格字样的消息当成迟到的开场。对着那一遍的会话文件：旧判据 {F["prev"]["rejudge_old"]}，修好的 {F["prev"]["rejudge_new"]}（mutations/on-e1de334c-a3-rejudge.txt）。判据修掉（`fa85326b`）之后第三遍整套重来；下面各节的数都是第三遍的。

### 返修之后的 20 单元（{H8}；RESULT 行带话那一句改了之后）

| 项 | 读数 |
|---|---|
| 结论 | {F["soak_result"]}，20 个单元里 {F["soak_units_passed"]} 个通过（结论行后面没有带话） |
| 时间 | {F["soak_driver"][0]}；{F["soak_driver"][1]}；soak.mjs {F["soak_secs"]} 秒 |
| 引擎 | 启动 {F["soak_units"][2]} 次、轮转 {F["soak_units"][3]} 次；暖场 Chief {F["warmup"]} 秒回 PONG |
| 正常单元 17 个 | 结果文件 {F["file_lo"]} 到 {F["file_hi"]} 秒落盘、中位数 {F["file_med"]} 秒；单元总耗时 {F["total_lo"]} 到 {F["total_hi"]} 秒、中位数 {F["total_med"]} 秒 |
| 三次中断 | {sents} |
| 轮转 | {F["soak_units"][3]} 次里 {F["rot_refused"]} 次第一次被拒，重试成功（K-034） |
| 收引擎（K-078 改的那一行） | {F["cleanup"]}；这一行输出里「注意」{len(F["soak_note_lines"])} 行 |
| 健康检查 | RESULT: {F["soak_health"]} |

### 返修之后的入库的验收清单（{H8}；没有设 `ACCEPT_CLONE_URL`，第 11、12 步走默认：clone 这个检出）

汇总头：`repo: {F["acc_repo"]}`、dirty {F["acc_dirty"]}；`{F["acc_clone"]}（…）`。{same}，accept rc=0；{F["acc_end"]}。{acc_t}。

| 步 | 结果 | 用时 |
|---|---|---|
{chr(10).join(rows)}

### 返修之后 K-075 的证据（清单自己核对的两行，和第 11、12 步输出里带 clone 的行）

> {F["acc_check"][0]}
> {F["acc_check"][1]}
> {F["w_mark"]}
>   OK   W1a git clone 成功（{F["w_clone_s"]} 秒）
> {F["w_result"]}
> {F["d_clone"]}
>   OK   clone 好了（{F["d_clone_s"]} 秒；提交 {F["d_sha"]}）
> {F["d_result"]}

要说明的：clone 用 {F["w_clone_s"]} 秒和 {F["d_clone_s"]} 秒，还是本地检出（从公开仓库克隆是 60 多秒，见上一节）。演示脚本 D1 那一行现在写的是「本地检出」——上一批的同一行写的是检出的路径。入库脚本（patches/mk26b.py）查过：这一遍清单、走查、演示的输出里，被测检出的路径 {CK} 出现在 {len(F["leak_files"])} 个文件里（查的是走查、演示的输出和清单自己的汇总；第 2、8 步的输出里安装器打印了插件的源码路径，在这个检出里，那是另一回事，不在查的范围）。新人的计时仍以从公开仓库克隆的那几遍为准。
"""

REVIEW = f"""**第一位审查者没有写结论。** 它是上一段会话请的只读子代理（任务书在 patches/review-prompt.md），09:23–09:40 在游离检出 /tmp/bot-wt/r38-review（头 `61fb02bc`）上做；审到一半那一段会话就结束了，最后那一段结论和最后的回复都没有拿回来。留下的是它边审边记的笔记和变异记录（reviews/，原样收进；reviews/README.md 是作者对这些记录的说明，不是它的结论）。笔记里写下、返修时处置的：

| 笔记里的发现（作者的编号，见 reviews/README.md） | 怎么处置 |
|---|---|
| 1 演示脚本原样写 clone 的地址（它记成 F1，待定级）：清单把被测的检出交给它之后，第 12 步的输出里是本机的路径 | 「输出里怎么称呼 clone 的地址」收成 scripts/lib/clone-source.sh 一份，三份脚本都从它取（`bbcce844`）；返修之后清单那一遍，走查、演示和清单的输出里没有被测检出的路径（入库脚本查过） |
| 2 它自己的变异存活 3 项：带令牌的那一支只剩 https（R02、R11）；库匹配 DSH_HOME 不认行首（R12） | 测试补上 http、git、ssh 的令牌地址（库、走查、清单三处）和名字以 DSH_HOME 结尾的另一个变量；重做的 N02、N38 和原样的 R12 都变红 |
| 3 clone 失败时地址进输出：本地路径不存在时 git 的报错进了 00-clone.txt；查询串里的令牌原样写进 S0.1 那一行 | 地址后面带着 ? 或 # 的也不写；地址不进输出的那几种，失败时不收 git 的报错，改收一句（`clone_failed_note`） |
| 4 清单不自己比对克隆到的提交，只靠人读 | 清单结尾自己核对，对不上多算一步不一致 |
| 5 README 说 red-1 的明细在 red-1b，其实那是另一遍 | 「先红后绿」那张表里改了 |
| 6 它记下、作者这样处置的：`ssh://git@主机/路径` 也归到「不写」（保守，库的头注释写明）；「收之前数不到只打注意、不判不过」和原设计一致，但只看 RESULT 行的人看不到（返修：结论行后面也带上）；K-048 那一行没转义的竖线（这一轮改掉）；patches/ 里的个人路径（K-055 同类，没动） | 见各行 |

它核过没问题的（笔记第 1、4、5、6 节）：入库的数逐个对上、文档计数、K-075 的证据够、截图抽看 6 张、新增行的凭证扫描。它没做完的：结论段（通过还是不通过、必改几条、不阻塞几条）。

**返修（11:16–11:45，提交 `bbcce844` 到 `b5a91a57`；重跑清单时又修了一处开场判据，`fa85326b`）。** 见上面「返修改的」那张表；先红后绿（第一版测试对着返修之前的脚本 {F["red3"].split(" in ")[0]}）；变异、全量、20 单元、清单都在 {H8} 的干净检出上重跑，数见各节的「返修之后」（第一次在 `8bbd5bc7` 上起的，那一遍全量带着一条红，停掉了，见「全量」和幻觉日志 H-198）。

**复核（返修之后另请的一位只读审查者，看返修和整个 PR）。** @@RECHECK@@"""

TODO = [
"- 重跑都是作者做的，不是审查者做的；复核（返修之后请的那一位）也是只读、不重跑。",
 "- 开场判据（K-080）改了之后，为证的只有第二遍那一遍会话文件的重判（旧 FAIL、新 PASS）和第三遍的整遍清单；没有收集到「人先说话、开场迟到」的真会话文件，那一条只有合成事件的测试守着。",
"- 第一位只读审查者的结论没有拿回来（那一段会话在它审到一半时结束）；这个 PR 合并前的结论由复核的那一位给（见「只读审查」一节）。",
"- 第 11、12 步这两遍克隆的都是本地检出；合并后从公开仓库克隆的那一遍另存一页（m27）。",
"- clone 成功时 git 的输出原样收：远程地址 clone 成功时 git 会不会把地址回显出来，没有实测（K-079）。本地检出和 `file://` 实测不会；失败的两种（本地路径、查询串里的令牌）不收 git 的报错。",
"- 「收之前数不到就出注意」那一支（连同结论行后面带话）只有假启动器的测试守着，20 单元里没见过它真的出现。",
"- 清单里别的全机器口径的读数没动（accept.sh 的 count()、演示脚本里几处 engines=）：它们是「这台机器上没有别的 DS-Bot」的前提，不是 K-078 说的那一行。",
f"- 老批变异里锚点过期的 {len(stale)} 项原样重跑时跳过（不算「还守着」）；它们的意思都按现在的写法重做进了新批，对照表见「变异检查」。",
"- ACCEPTANCE 的 §4 证据索引没有加 m19 之后的目录（以前就没有加，这一轮也没补）。",
"- 合并后的回测另存一页（m27）。",
"- 等用户定的六件不变（K-057；K-058、K-059、K-060 是否并进 K-054；bot-reap 白名单；CLAUDE.md；~/.bash_history；要不要换 key）。",
]

# ---- 题目、一句话结论
s = sub1(s, "（2026-12-11 07:23–09:18，分支 `p10-r38-clone-source`，PR #70；@@TITLE_REVIEW@@）",
         f"（2026-12-11 07:23–{END}，分支 `p10-r38-clone-source`，PR #70；合并前的只读审查没有写完结论，照它的笔记返修，返修之后另请一位审查者复核，见「只读审查」一节）", "题目的时间和审查说明")
s = sub1(s, "@@ONE_REVIEW@@", f"合并前的只读审查写到一半，那一段会话就结束了，结论段没有写（它的笔记原样收在 reviews/）；作者照笔记返修，返修之后变异、全量、20 单元和清单都在 `{H8}` 的干净检出上又跑了一遍，见各节的「返修之后」。", "一句话结论里的审查说明")
# ---- 怎么做的
s = sub1(s, "上的两个提交，见下一节 |", "上的提交，见下一节（第一版两个；只读审查之后返修三个，审查者的记录入库一个，补清单一个，开场判据一处） |", "怎么做的·被测")
s = sub1(s, "上，一件跑完再起下一件 |", f"上，一件跑完再起下一件；返修之后的变异、全量、20 单元和清单在 {CK}（`{H8}`）上，同样 |", "怎么做的·检出")
s = sub1(s, "和「输出目录里已有记录就拒绝」）。key 只进环境变量，不打印、不落盘 |",
         "和「输出目录里已有记录就拒绝」）；返修之后：`patches/rerun-3.sh`（依次跑变异、开场判据的变异、全量、清单、20 单元；去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR——它们指向真实的数据目录，判据用不着）。key 只进环境变量，不打印、不落盘 |", "怎么做的·驱动")
s = sub1(s, "20 单元 08:15:32–08:27:50；清单 08:27:50–08:48:18 |",
         f"20 单元 08:15:32–08:27:50；清单 08:27:50–08:48:18。返修：11:16 接手，改和测试到 11:45（提交 `bbcce844`、`ab2c911a`、`b5a91a57`、`8bbd5bc7`）；补清单 `e1de334c`（12:11）、修开场判据 `fa85326b`（12:56）；第三遍：变异 {t0}–{F["t_mut"]}、开场判据的变异到 {F["t_a3"]}；全量到 {t[1]}；清单到 {t[2]}；20 单元到 {t[3]} |", "怎么做的·时间")
# ---- 改了什么
row = line1(s, "| `d22d100f` | 08:05:43 |", "提交表的 d22d100f 行")
s = sub1(s, row + "\n", row + "\n" + f"""| `bbcce844` | 11:39:36 | 返修：新 `scripts/lib/clone-source.sh`（`clone_kind`、`clone_failed_note`），走查、演示、清单三份都从它取；地址后面带着 ? 或 # 的也不写；clone 失败而地址不进输出时不收 git 的报错；清单结尾自己核对第 11、12 步克隆到的提交；20 单元的 RESULT 行后面带上那句话；三份测试 19 → 37 条；ACCEPTANCE 的 pytest 行 404 → 422；三个脚本被改了的证据目录重生成 SHA256SUMS |
| `ab2c911a` | 11:41:34 | 测试再补两处：假的走查、演示脚本各多打一行更早的 RESULT（清单读的是最后一行）；演示脚本在地址可以写时 clone 失败的报错引得到。pytest 行 423 |
| `b5a91a57` | 11:44:22 | 测试再补一处：ac1-lib.sh 取库之后两个函数都要认 |
| `8bbd5bc7` | 11:45:06 | 只读审查者的进度笔记和变异记录入库（reviews/；它没有写结论） |
| `e1de334c` | 12:11:29 | 补 m26 的 SHA256SUMS：上一个提交收了 reviews/ 的 9 个文件，却没有重生成清单——在它的干净检出上全量是 1 failed（evidence_checksums_test）。只重生成清单，脚本和测试没动。第二批的第二遍在这个提交的干净检出上跑完了四段（清单第 8 步不一致，见下一行） |\n| `fa85326b` | 12:55:54 | 开场判据 A3（`scripts/fresh_boot_evidence.py`）：Chief 在首条人类消息之前开过场时，后面回答里的「Chief of Staff」不再当成迟到的开场——第二遍重跑清单第 8 步的假 FAIL（K-080）；测试多 3 条，pytest 行 423 → 426。第二批（第三遍）的数都在这个提交的干净检出上 |

之后的提交只收证据、补文档，见 PR #70 的正文。
""", "提交表加返修四个")
s = before(s, "**两个取舍，为什么这样定**：", FILES, "返修改的文件表")
# ---- 先红后绿
s = sub1(s, "| red-1-first-version-of-the-tests.txt | 7 failed in 0.09s；明细在 red-1b-first-version-detail.txt |",
         "| red-1-first-version-of-the-tests.txt | 7 failed in 0.09s（只留了这个结尾；red-1b-first-version-detail.txt 是另一遍的明细：15 failed, 1 passed，带 subTest 的那条父测试记成了通过，H-190） |", "先红后绿·red-1 那一行")
row = line1(s, "| 最后那版测试对着「五份脚本还原成 `08b0d635`」（变异 M00） |", "先红后绿·M00 行")
s = sub1(s, row + "\n", row + "\n" + f"""| 返修的第一版测试（三个文件，对着返修之前的脚本 `61fb02bc`） | red-3-rework-first-version.txt | {F["red3"]} |
| 返修实现之后，三个文件（之后又多 1 条） | green-5-rework-three-files.txt | {F["green5"]} |
| 返修之后的最后那版测试对着「六个脚本还原成 `61fb02bc`、删掉 clone-source.sh」（变异对照 R00） | ../mutations/on-{H8}-mut-r38b.txt | {F["mut_r00_tail"]} |\n| 开场判据的第一版测试（对着修之前的判据 `e1de334c`） | red-4-a3-first-version.txt | {F["red4"]}（只留了这个结尾；红的就是「回答里带人格字样不算迟到的开场」那一条） |\n| 修了之后，三个文件 | green-6-a3-three-files.txt | {F["green6"]} |\n| 对着第二遍那一遍的会话文件重判 | ../mutations/on-e1de334c-a3-rejudge.txt | 旧判据：{F["prev"]["rejudge_old"]}；修好的：{F["prev"]["rejudge_new"]} |
""", "先红后绿·加三行")
s = sub1(s, "见幻觉日志 H-194），不是凭证。", "见幻觉日志 H-194），不是凭证。reviews/review-1-notes.md 里也引了 1 处（审查者的笔记，原样收进）。", "先红后绿·假令牌的说明")
# ---- 变异检查、全量
s = before(s, "## 全量", MUT, "变异检查·返修之后")
row = line1(s, "`d22d100f` 的干净检出上：404 passed, 4 subtests passed in 213.96s；", "全量那一段")
s = sub1(s, row, row + f"\n\n{H8} 的干净检出上：{F['pytest']}；{F['mc']}（mutations/on-{H8}-pytest.txt、on-{H8}-model-check.txt）。比返修之前多 22 条：`clone_source_test.py` 8 → 25 条、`engine_pids_test.py` 多 1 条、`verdict_rerun_findings_test.py` 多 1 条、`fresh_boot_evidence_test.py` 多 3 条（开场判据）。第一次是在 `8bbd5bc7` 的干净检出上跑的：1 failed, 422 passed, 7 subtests passed in 221.62s——红的就是漏清单那一条（evidence_checksums_test：reviews/ 的 9 个文件不在 m26 的 SHA256SUMS 里；尾部在 rerun-stopped-1/）；那一遍起跑的清单停掉了，数不用（见幻觉日志 H-198）。", "全量·返修之后")
# ---- 重跑
s = before(s, "## 截图", RERUN, "重跑·返修之后三节")
# ---- 截图
row = line1(s, "- rerun-accept/shots/foot/02-plugins.png：", "截图那一条")
s = sub1(s, row, row + f"\n\n返修之后那一遍又收了 {F['png2']} 张，在 rerun-accept-2/ 下，构成相同。作者打开看过 3 张，和第一批相同的三处：\n\n- rerun-accept-2/clean-install-walk/shots/03-chief-opening.png：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），1:33 PM 的开场白——这一遍是英语：「Hi! I'm Chief, your Bot team's Chief of Staff. I'll run the team for you … What would you like the team to help with first?」（第 8 步那一遍的开场是中文「首席管家」，见上面 K-080），输入框 Message Chief；\n- rerun-accept-2/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「任务完成 ✅ Recorder-A 已在团队工作区创建 classroom-A.txt，我已亲自读取回验：文件内容仅一行 HIVEBOT-A-OK，确认无误。」（1:36 PM）；\n- rerun-accept-2/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着。", "截图·返修之后")
# ---- 只读审查
s = sub1(s, "@@REVIEW@@", REVIEW, "只读审查一节")
# ---- 没做的
i = s.index("\n## 没做的\n"); j = s.index("\n## 文件\n", i)
s = s[:i] + "\n## 没做的\n\n" + "\n".join(TODO) + "\n" + s[j:]
log.append("改：没做的")
# ---- 文件
row = line1(s, "| mutations/ | on-d22d100f-mut-r38.txt", "文件表·mutations")
s = sub1(s, row, row + f"""
| rerun-2-driver.out | 返修之后那一次总驱动的输出（patches/rerun-2.sh：变异、全量、清单、20 单元四段的退出码和时刻） |
| mutations/（第二批） | on-{H8}-mut-r38b.txt（四批，共 {tot[0]} 项）、on-{H8}-pytest.txt、on-{H8}-model-check.txt |
| rerun-stopped-1/ | 第二批的第一次（在 `8bbd5bc7` 上）：总驱动的输出、那一遍全量的尾部（1 failed：m26 的 SHA256SUMS 漏了 reviews/）。清单起到第 1 步就停了，这一遍的数不用 |\n| rerun-2-prev-driver.out、rerun-accept-2-prev/、rerun-soak-2-prev/ | 第二遍（`e1de334c`）：总驱动的输出、清单的汇总和各步输出（这一遍没收截图）、20 单元的输出 |\n| mutations/（第二遍和重判） | on-e1de334c-mut-r38b.txt、-pytest.txt、-model-check.txt；on-e1de334c-a3-rejudge.txt（同一批会话文件，旧判据 FAIL、修好的 PASS）；on-e1de334c-a3-diag.txt（逐会话看 A3 的诊断，脚本是 patches/a3-diag.py） |\n| mutations/（开场判据） | on-{H8}-mut-a3.txt（4 项，都变红） |
| rerun-accept-2/、rerun-soak-2/ | 返修之后那一遍（{H8}）：构成和 rerun-accept/、rerun-soak/ 相同 |
| tdd/（第二批） | red-3-rework-first-version.txt、green-5-rework-three-files.txt、red-4-a3-first-version.txt、green-6-a3-three-files.txt |""", "文件表·第二批")
row = line1(s, "| patches/ | 这一轮的脚本：", "文件表·patches")
s = sub1(s, row, row + "\n| patches/（第二批） | mutate-r38b.py（四批变异）、mutate-a3.py（开场判据的变异 4 项）、a3-diag.py（对着会话文件逐条看 A3 的诊断）、rerun-2.sh、rerun-3.sh（第二、第三遍的总驱动）、mk26b.py（入库，多查一条：被测检出的路径不许进输出）、mk26facts-b.py（取数）、docs-r38b.py（本页的返修补丁）、docs-r38c.py（其它文档的返修补丁）；提交说明 msg-e、msg-f、msg-g、msg-h、msg-i、msg-j.txt；sha-e、sha-f、sha-h、sha-i、sha-j.txt；recheck-prompt.md（复核的任务书） |", "文件表·patches 第二批")
s = sub1(s, "| reviews/ | 只读审查者的记录（有了才收） |", "| reviews/ | 第一位只读审查者的进度笔记（没有结论段）、它的两批变异的脚本和输出、作者 27 项的复跑、它的探针、README.md（作者的说明）；复核的记录有了才收 |", "文件表·reviews")
n = sum(1 for p in D.rglob("*") if p.is_file() and p.name not in ("README.md", "SHA256SUMS"))
s = sub1(s, "共 112 个文件，另有本页和 SHA256SUMS（113 行）。", f"共 {n} 个文件，另有本页和 SHA256SUMS（{n + 1} 行）（这一页定稿时现算的）。", "文件数")
row = line1(s, "bash patches/accept-run.sh /path/to/clean-checkout /tmp/accept-out", "复现·清单")
s = sub1(s, row, row + "\n# 返修之后（第二批）：变异四批（新批有存活或跳过就退出 1）；总驱动（变异、全量、清单、20 单元依次跑）\npython3 patches/mutate-r38b.py /path/to/clean-checkout /tmp/mut-out-b.txt\npython3 patches/mutate-a3.py /path/to/clean-checkout\nbash patches/rerun-3.sh /path/to/clean-checkout", "复现·第二批")
print("生成稿", len(s.splitlines()), "行；文件", n)
print("\n".join(log))
assert s.count("@@") == 2, s.count("@@")      # 只剩 @@RECHECK@@
if not WRITE:
    print("干跑：没有写")
    sys.exit(0)
P.write_text(s, encoding="utf-8")
print("已写入")
