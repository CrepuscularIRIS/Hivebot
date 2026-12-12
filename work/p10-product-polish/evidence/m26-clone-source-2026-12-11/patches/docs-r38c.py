#!/usr/bin/env python3
"""第 38 轮返修之后：产品文档、PLAN、work/LOG.md 补上返修这一段（m26 的 README 另有 docs-r38b.py）。
数从 /tmp/r38-run/m26b-facts.json 读。用法：python3 docs-r38c.py <检出> [--write]     不带 --write 是干跑：只报告锚点，不写。
锚点对不上（对上 0 处或多处）直接断言失败——按内容找，不按行号。复核的结论留成 @@…_RECHECK@@，等复核回来再填（docs-r38d.py）。"""
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
F = json.loads(Path("/tmp/r38-run/m26b-facts.json").read_text(encoding="utf-8"))
M26 = "`work/p10-product-polish/evidence/m26-clone-source-2026-12-11`"
H8 = F["mut_head"]            # e1de334c（提交 I：补 m26 的 SHA256SUMS；第二批都在它的干净检出上）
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


def same() -> str:
    return "和期望一致的步骤 %s、不一致的步骤 %s" % tuple(F["acc_same"])


tot = F["mut_total"]
chk = F["acc_check"]
# 提交号从变异输出头取（8 位）；核对那两行里的短 sha 是 7 位
short = F["acc_check"][0].split("克隆到的提交：")[1].split("；")[0]
assert H8.startswith(short), (H8, short)
stale_a = [x for x in F["mut_skipped"] if x.startswith(("A", "B", "C", "D", "E"))]
stale_b = [x for x in F["mut_skipped"] if x.startswith("R")]
sents = "；".join(F["inter"])

# ===================== KNOWN-ISSUES =====================
P = REPO / "docs/product/KNOWN-ISSUES.md"; s = P.read_text(encoding="utf-8")
s = sub1(s, "第 38 轮修掉 K-075、K-078），基座 DS-Bot 0.4.7", "第 38 轮修掉 K-075、K-078，只读审查之后返修，返修时新增 K-079；重跑清单时又修掉 K-080），基座 DS-Bot 0.4.7", "KI 第 3 行")
s = sub1(s, "auto-update.sh status|off|on", "auto-update.sh status\\|off\\|on", "KI K-048 行里没转义的竖线")
s = sub1(s, "合并前的清单重跑 14 步一致，第 11、12 步克隆到的就是被测提交（" + M26 + "） |",
         "合并前的清单重跑 14 步一致，第 11、12 步克隆到的就是被测提交。**同轮只读审查之后返修**（`bbcce844` 起）：演示脚本的 D1 那一行原来原样写 clone 的地址，清单把被测的检出交给它之后，第 12 步的输出里就是本机的路径——「输出里怎么称呼 clone 的地址」收成 `scripts/lib/clone-source.sh` 一份，三份脚本都从它取；地址后面带着 ? 或 # 的也不写；clone 失败而地址不进输出时不收 git 的报错（里面带着地址），改收一句；清单结尾自己核对第 11、12 步克隆到的提交是不是被测的提交，对不上多算一步不一致（以前只靠人读）。返修之后清单重跑 " + same() + "，两步克隆到的提交就是 `" + H8 + "`（清单自己核对：「" + F["acc_check"][0] + "」），走查、演示和清单的输出里没有被测检出的路径（" + M26 + "） |", "KI K-075 行")
s = sub1(s, "那一行是「收之前数到 1 个」、收后 0（" + M26 + "）。清单里别的全机器口径的读数没动 |",
         "那一行是「收之前数到 1 个」、收后 0（" + M26 + "）。返修（`bbcce844`）：收之前没数到时，RESULT 行后面也带上那句话（只看结论行的人也看得到）；不进 PASS 条件的口径不变。返修之后重跑 " + F["soak_units"][0] + " 个单元里 " + F["soak_units"][1] + " 个通过，收引擎那一行是「" + F["cleanup"] + "」，RESULT 行后面没有带话（" + M26 + "/rerun-soak-2/）。清单里别的全机器口径的读数没动 |", "KI K-078 行")
k78 = line1(s, "| K-078 |", "KI K-078 行")
s = sub1(s, k78 + "\n", k78 + "\n" +
         "| K-080 | 开场判据（`scripts/fresh_boot_evidence.py` 的 A3）把首条人类消息之后第一句带「chief of staff」的消息当成迟到的开场：Chief 的开场里没有这几个字（实测写的是「首席管家」）、剧本重启后用英语问它「who are you」时，它回答里的「Chief of Staff」就被当成了迟到的那一句，fresh-boot 判据假 FAIL，入库的验收清单第 8 步不一致、第 10 步不跑。以前没撞上，是因为开场里恰好带着这几个字 | PR #70（`fa85326b`）：Chief 在首条人类消息之前开过场（有文字的一条 assistant 消息）之后，再出现带人格字样的消息不判 FAIL，交给「kickoff relay 之后先于人开口」的第二锚；之前没有开过场的仍是 FAIL。测试多 3 条（先红后绿），对着出问题的那一遍会话文件重判是 PASS；变异 4 项都变红；修掉之后整遍清单 " + same() + "（" + M26 + "/rerun-accept-2/） |\n", "KI 已修新增 K-080 行")
row = line1(s, "| K-062 |", "KI K-062 行")
s = sub1(s, row + "\n", row + "\n" +
         "| K-079 | 判据脚本 clone 成功时，git 的输出原样收进走查的 `00-clone.txt` 或演示的 `steps/00-clone.txt`：远程地址 clone 成功时 git 会不会把地址回显出来（比如查询串里的令牌），没有实测。实测过的：本地检出和 `file://` 不会；clone 失败的两种（本地路径、查询串里的令牌）地址不进输出时不收 git 的报错 | 带令牌的地址 clone 成功时，令牌有可能进输出，再随证据进公开仓库 | 未修（判据脚本只用本地的检出，或者不带令牌的公开地址；要实测得有一个远程的、带令牌的仓库） | `scripts/lib/clone-source.sh` 的头注释；" + M26 + "/README.md「返修」 |\n", "KI 新增 K-079 行")
s = sub1(s, "；@@KI_REVIEW@@重跑本身是作者做的。",
         "。它写到一半那一段会话就结束了，结论段没有写（笔记和变异记录在 reviews/，reviews/README.md 是作者的说明，不是它的结论）；作者照笔记返修（演示脚本原样写地址、令牌那一支只守 https、DSH_HOME 不认行首、clone 失败时地址进输出、清单不自己比对）；重跑清单时又查出开场判据的一处假 FAIL（K-080），同轮修掉；返修之后另请一位只读审查者复核整个 PR 和返修：@@KI_RECHECK@@。重跑本身是作者做的。", "KI 第四节")
rows = [l for l in s.split("\n") if l.startswith("| K-")]
assert len(rows) == 79 and max(l.split(" | ")[0] for l in rows) == "| K-080", (len(rows), rows[-1][:20])
OUT = {"docs/product/KNOWN-ISSUES.md": s}

# ===================== ACCEPTANCE =====================
P = REPO / "docs/product/ACCEPTANCE.md"; s = P.read_text(encoding="utf-8")
s = sub1(s, "@@AC_REVIEW@@", "合并前请了只读审查，审查者写到一半那一段会话就结束了、没有写结论（笔记在 `m26-clone-source-2026-12-11/reviews/`）；作者照笔记返修，返修之后另请一位审查者复核（@@AC_RECHECK@@）。重跑都是作者做的。", "AC 复跑人")
s = sub1(s, "收引擎那一行是「收之前数到 1 个」、收后 0（`m26-clone-source-2026-12-11/rerun-soak/`）",
         "收引擎那一行是「收之前数到 1 个」、收后 0（`m26-clone-source-2026-12-11/rerun-soak/`）。**第 38 轮返修之后**（" + F["soak_driver"][0].split("；")[1].replace("起跑时 ", "") + " 到 " + F["soak_driver"][1].split()[-1] + "，`" + H8 + "`，作者；RESULT 行带话那一句改了之后）：" + F["soak_units"][1] + "/" + F["soak_units"][0] + "，" + F["soak_secs"] + " 秒，引擎启动 " + F["soak_units"][2] + " 次、轮转 " + F["soak_units"][3] + " 次；暖场 " + F["warmup"] + " 秒回 PONG；正常单元 17 个：结果文件 " + F["file_lo"] + " 到 " + F["file_hi"] + " 秒落盘、中位数 " + F["file_med"] + " 秒，单元总耗时 " + F["total_lo"] + " 到 " + F["total_hi"] + " 秒、中位数 " + F["total_med"] + " 秒；三次中断：" + sents + "；收引擎那一行是「" + F["cleanup"] + "」，" + F["soak_result"] + "（后面没有带话）（`m26-clone-source-2026-12-11/rerun-soak-2/`）", "AC 20 单元行")
s = sub1(s, "`m24-criteria-residue-2026-12-11/`、`m26-clone-source-2026-12-11/` |", "`m24-criteria-residue-2026-12-11/`、`m26-clone-source-2026-12-11/`（返修那一遍在它的 rerun-soak-2/ 下） |", "AC 20 单元行的证据栏")
row = line1(s, "| 入库的验收清单 `m15-wait-window-2026-12-09/scripts/accept.sh`", "AC 清单行")
assert row.endswith("证据 `m26-clone-source-2026-12-11` |"), row[-60:]
t = [l for l in F["acc_driver"] if "起跑时" in l][0].split()[-1] + " 到 " + [l for l in F["acc_driver"] if "跑完后" in l][0].split()[-1]
s = sub1(s, row, row[:-2] + "。**第 38 轮返修之后**（合并前，" + t + "，`" + H8 + "`，作者；清单结尾加了自己核对的几行、三份脚本的 clone 来源改从 scripts/lib/clone-source.sh 取之后）：" + same() + "，accept rc=0；" + F["acc_end"] + "；清单自己核对的两行：「" + F["acc_check"][0] + "」「" + F["acc_check"][1] + "」；第 11 步 clone " + F["w_clone_s"] + " 秒、第 12 步 clone " + F["d_clone_s"] + " 秒（clone 来源：本地检出）。这一遍之前在 `e1de334c` 上跑过一遍，第 8 步被开场判据的假 FAIL 拦下（第 8 步不一致 1 步、第 10 步没跑；K-080），判据修掉之后在 `" + H8 + "` 上整套重跑，上面的数是重跑的；证据 `m26-clone-source-2026-12-11/rerun-accept-2/`（前一遍在 rerun-accept-2-prev/） |", "AC 清单行末尾")
OUT["docs/product/ACCEPTANCE.md"] = s

# ===================== RELEASE-NOTES =====================
P = REPO / "docs-public/RELEASE-NOTES.md"; s = P.read_text(encoding="utf-8")
row = line1(s, "  - 20 单元判据收尾打印的引擎个数，以前是全机器的", "RN 20 单元那一条")
s = sub1(s, row + "\n", row + "\n" +
         "  - 同一轮只读审查之后返修：演示脚本原来会在输出里原样写 clone 的地址（验收清单把被测的代码交给它之后，写的就是本机的路径）。现在「输出里怎么称呼这个地址」三份脚本共用一份判断（`scripts/lib/clone-source.sh`）：本地的路径、带着用户名或令牌的地址、后面带着 ? 或 # 的地址都不写；clone 失败时不收带着地址的 git 报错。验收清单还会自己核对这两步克隆到的提交是不是被测的提交，对不上就多算一步不一致（以前只靠人读）。20 单元判据收之前没数到自己的引擎时，结论行后面也会带上那句话。\n"
         "  - 重跑验收清单时又查出一处：开场判据会把 Chief 回答里的「Chief of Staff」当成迟到的开场（它的开场写的是「首席管家」），验收清单因此假 FAIL 了一次。改成 Chief 先于人开过场就不算迟到；人先说话、开场迟到的仍然算不过（K-080）。\n", "RN 改了什么")
row = line1(s, "- **数**：测试 393 条到 404 条", "RN 数那一条")
s = sub1(s, row, row[:-1] + "。返修之后测试 426 条（开场判据补 3 条）；变异四批共 " + str(tot[0]) + " 项（老批 48 项原样重跑、新批 39 项、对照 1 项），变红 " + str(tot[1]) + " 项，写法变了的 " + str(tot[3]) + " 项跳过（它们的意思都按新写法重做进了新批）；开场判据的变异 4 项都变红；全量 426 条全过（`" + H8 + "`）。", "RN 数那一条末尾")
row = line1(s, "- **重跑**（作者）：20 单元在 `d22d100f` 上", "RN 重跑那一条")
s = sub1(s, row, row[:-1] + "。返修之后在 `" + H8 + "` 上又跑了一遍：20 单元 " + F["soak_units"][1] + "/" + F["soak_units"][0] + "（" + F["soak_secs"] + " 秒）；入库的验收清单：" + same() + "，清单自己核对第 11、12 步克隆到的提交就是 `" + H8 + "`。", "RN 重跑那一条末尾")
s = sub1(s, "AI 幻觉日志这一轮新增七条（H-189 到 H-195，共 195 条）。", "AI 幻觉日志这一轮新增七条（H-189 到 H-195）；返修和重跑时又新增四条（H-196 到 H-199，共 199 条）。", "RN 更正那一条")
s = sub1(s, "- **只读审查（合并前）**：@@RN_REVIEW@@", "- **只读审查（合并前）**：审查者写到一半那一段会话就结束了，没有写结论；作者照它留下的笔记返修，返修之后另请一位审查者复核：@@RN_RECHECK@@", "RN 审查那一条")
s = sub1(s, "- **没做的**：演示脚本自己的输出仍会原样写 clone 的地址（没改）；清单里别的全机器口径的读数没动；合并后的回测另记。",
         "- **没做的**：clone 成功时 git 的输出原样收，远程地址 clone 成功时会不会回显地址没有实测（K-079）；清单里别的全机器口径的读数没动；合并后的回测另记。", "RN 没做的")
OUT["docs-public/RELEASE-NOTES.md"] = s

# ===================== AI-HALLUCINATION-LOG =====================
P = REPO / "docs/product/AI-HALLUCINATION-LOG.md"; s = P.read_text(encoding="utf-8")
s = sub1(s, "第 38 轮七条；", "第 38 轮七条，返修四条；", "幻觉日志版本行")
s = sub1(s, "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 68 |", "| 判据写错 | 测试或判据脚本自身的毛病：前提错、判得太宽松、参数传错、没跑完却报通过 | 70 |", "幻觉日志分类计数·判据写错")
s = sub1(s, "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 66 |", "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 68 |", "幻觉日志分类计数·工具误用")
row = line1(s, "| H-195 |", "H-195 行")
cells = row.split(" | ")
assert len(cells) == 8, len(cells)
cells[3] += "；09:13 那一遍先重生成 m24、m25 的 SHA256SUMS、后改它们的 README，守卫当场报 README.md: FAILED（顺序反了）；README 里说 red-1 的明细在 red-1b，其实那是另一遍（只读审查者指出）"
cells[6] += "；返修时先改 README、后重生成 SHA256SUMS，表里那一句改掉了"
new195 = " | ".join(cells)
s = sub1(s, row, new195 + "\n" +
         "| H-196 | 第 38 轮返修 | 判据写错 | 返修的新测试自己的毛病一批，都在实现之前或提交之前自己查出：默认地址那一条的正则里美元符写了两次（匹配不到）；清单的假检出里没有取库，来源那一栏是空的，却去查别的断言；`assertRegex` 少了多行模式，带 `$` 的正则匹配不到；拿「被测的」当不许出现的字，而新加的核对那一行本来就有这三个字；把 `printf` 的换行想成两个字符 | 测试时红时绿、报的不是要报的地方；都没有进库 | 第一遍红的条数和自己数的不一样；转绿之后回读失败的几条 | 逐个改掉；最后那版测试对着「返修都没有」又红了一遍（变异对照 R00） | " + M26 + "/tdd/red-3-rework-first-version.txt、green-5-rework-three-files.txt；" + M26 + "/mutations/on-" + H8 + "-mut-r38b.txt |\n" +
         "| H-197 | 第 38 轮返修 | 工具误用 | 载体和流程的错一批：run_code 的 JS 里把「美元符加花括号」写进了模板字符串，整段失败一次；误发了一个空的工具调用（什么都没做）；变异脚本的 load_old 先以为入库的两份清单都是字面量（作者那份有拼接，取不出来），改了两遍才对；提交审查者笔记那一次（`8bbd5bc7`），凭证扫描报 1 行命中，没有停下来判断就提交了——命中的是审查者笔记里引的测试假令牌，不是凭证 | 白跑三四步；提交和扫描结果没有对上就进了库 | 报错、回读、事后看扫描输出 | 逐个改掉；证据页的说明里补上那一处命中；模板里一律用占位符；扫描有命中，先判断、写明，再提交 | " + M26 + "/reviews/README.md；" + M26 + "/patches/mk26b.py、mutate-r38b.py |\n" +
         "| H-198 | 第 38 轮返修 | 工具误用 | 提交审查者笔记那一次（`8bbd5bc7`）收了 reviews/ 的 9 个文件，没有重生成 m26 的 SHA256SUMS，提交前只跑了凭证扫描、没跑文档守卫；接着就在它的干净检出上起了第二批（变异 13 分钟、全量 4 分钟跑完，清单起了第 1 步） | 被测提交自己带着一条红的全量（evidence_checksums_test：9 个文件不在清单里）；那一批的数不能用，白跑约 17 分钟 | 全量的尾部是 1 failed, 422 passed；后台跑的时候没有先看前一段的结果 | 停掉清单；补清单成新提交 `e1de334c`（三个文档守卫 32 passed）；在它的干净检出上重跑了一遍（第二遍），清单第 8 步又被开场判据的假 FAIL 拦下（H-199）；再修判据（`" + H8 + "`），第三遍整套重来，记进各节的数都是第三遍的 | " + M26 + "/rerun-stopped-1/；" + M26 + "/patches/rerun-2.sh |\n"
         "| H-199 | 第 38 轮返修之后 | 判据写错 | 开场判据 A3 写成「首条人类消息之后出现带 chief of staff 的消息就是迟到的开场」。返修之后重跑清单，Chief 的开场是中文「首席管家」（比人早 2 秒），剧本重启后用英语问「who are you」，它的回答里有「Chief of Staff」——判据判 FAIL，清单第 8 步不一致。之前十几轮没撞上，只是因为开场里恰好带着这几个字 | 入库的验收清单假 FAIL 一次（11 步一致、1 步不一致），第二遍重跑的数不能用，白跑约 20 分钟 | 作者没有直接重跑一遍了事：读会话文件（patches/a3-diag.py），按事件顺序对上开场、首条人类消息、回答的时刻 | 先写测试（对着旧判据红），再改判据；对着出问题的那一遍会话文件重判是 PASS；变异 4 项都变红（`fa85326b`）。开场判据的锚是字样，字样不一定在开场里：判「迟到」之前先看有没有开过场；清单哪一步红了先查原因，不重跑一遍了事 | " + M26 + "/rerun-accept-2-prev/、mutations/on-e1de334c-a3-rejudge.txt、on-e1de334c-a3-diag.txt；" + M26 + "/patches/a3-diag.py、mutate-a3.py |", "H-195 补两句、新增 H-196 到 H-199")
rows = [l for l in s.split("\n") if l.startswith("| H-")]
kinds = {}
for l in rows:
    k = l.split(" | ")[2]; kinds[k] = kinds.get(k, 0) + 1
assert len(rows) == 199 and [l.split(" | ")[0] for l in rows] == ["| H-%02d" % n for n in range(1, 10)] + ["| H-%d" % n for n in range(10, 200)], (len(rows), rows[-1][:12])
assert kinds == {"事实记错": 28, "结论下早了": 26, "判据写错": 70, "工具误用": 68, "误操作": 7}, kinds
OUT["docs/product/AI-HALLUCINATION-LOG.md"] = s

# ===================== PLAN =====================
P = REPO / "work/p10-product-polish/PLAN.md"; s = P.read_text(encoding="utf-8")
s = sub1(s, "> 长程 goal：goal-9405d918-bdf7-454a-9201-799ef69a2f36（上限 500 轮）。",
         "> 长程 goal：goal-c519bdf0-6e5a-48a1-a2d6-facfcc7fc3b4（上限 457 轮；2026-12-11 换会话时重建——上一个 goal-9405d918-bdf7-454a-9201-799ef69a2f36 用掉了 43 轮，两个合起来还是 500 轮）。", "PLAN 第 3 行的 goal")
row = line1(s, "- [x] K-075（第 37 轮记，第 38 轮修，PR #70，", "PLAN K-075")
s = sub1(s, row, row + " 同轮只读审查之后返修（`bbcce844` 起）：演示脚本的 D1 那一行原来原样写 clone 的地址（清单把被测的检出交给它之后，第 12 步的输出里就是本机的路径）；「输出里怎么称呼 clone 的地址」收成 `scripts/lib/clone-source.sh` 一份，三份脚本都从它取；地址后面带着 ? 或 # 的也不写；clone 失败而地址不进输出时不收 git 的报错；清单结尾自己核对第 11、12 步克隆到的提交，对不上多算一步不一致。返修之后（作者，`" + H8 + "`）整遍清单 " + same() + "，清单自己核对的两步克隆到的提交就是 `" + H8 + "`，输出里没有被测检出的路径；老批里写法变了的 " + str(len(stale_a) + len(stale_b)) + " 项变异按新写法重做进了新批（" + M26 + "「返修」）。", "PLAN K-075 那一条末尾")
row = line1(s, "- [x] K-078（第 37 轮只读审查之后记，第 38 轮修，PR #70，", "PLAN K-078")
s = sub1(s, row, row + " 返修（`bbcce844`）：收之前没数到时，RESULT 行后面也带上那句话；重跑 " + F["soak_units"][1] + "/" + F["soak_units"][0] + "，那一行是「" + F["cleanup"] + "」，RESULT 行后面没有带话（" + M26 + "/rerun-soak-2/）。\n" +
         "- [ ] K-079（第 38 轮返修时记）：判据脚本 clone 成功时 git 的输出原样收；远程地址（带令牌、带查询串）clone 成功时 git 会不会回显地址，没有实测。实测过的：本地检出、`file://` 不会；失败的两种（本地路径、查询串里的令牌）地址不进输出时不收 git 的报错。归我们；要实测得有一个远程的、带令牌的仓库。\n"
         "- [x] K-080（第 38 轮返修之后重跑清单时记、同轮修，PR #70，`fa85326b`）：开场判据 A3 把 Chief 回答里的「Chief of Staff」当成迟到的开场（开场写的是「首席管家」），入库的验收清单第 8 步假 FAIL。改成 Chief 先于人开过场就不算迟到；人先说话、开场迟到的仍然算不过。测试多 3 条（先红后绿），对着那一遍会话文件重判是 PASS，变异 4 项都变红；修掉之后整遍清单 " + same() + "（" + M26 + "/rerun-accept-2/）。", "PLAN K-078 末尾、新增 K-079、K-080")
OUT["work/p10-product-polish/PLAN.md"] = s

# ===================== work/LOG.md =====================
P = REPO / "work/LOG.md"; s = P.read_text(encoding="utf-8")
s = sub1(s, "**只读审查（合并前）。** @@LOG_REVIEW@@",
         "**只读审查（合并前；上一位审查者没有写结论）。** 09:20 请的 review-r38 在游离检出 /tmp/bot-wt/r38-review（头 `61fb02bc`）上从 09:23 审到 09:40，那一段会话就结束了：进度笔记、它自己两批变异的记录、作者 27 项在它的检出上的复跑都在（原样收进 m26 的 reviews/，m26/reviews/README.md 是作者的说明），**结论段没有写，最后的回复也没有拿回来**。11:16 换会话接手，照笔记处置——它记下的：演示脚本原样写 clone 的地址（它记成 F1）；它自己的变异存活 3 项（带令牌的那一支只剩 https 也红不了、库匹配 DSH_HOME 不认行首也红不了）；clone 失败时地址进输出（它的探针：本地路径不存在时 git 的报错进了 00-clone.txt，查询串里的令牌原样写进 S0.1 那一行）；清单不自己比对克隆到的提交；README 说 red-1 的明细在 red-1b、其实那是另一遍。另 6 条它记下、作者处置的见 m26 的 README「只读审查」一节。\n\n" +
         "**返修（11:16–11:45，提交 `bbcce844`、`ab2c911a`、`b5a91a57`，审查者的记录 `8bbd5bc7` 入库；产品代码、安装器、教程没动）。** 新 `scripts/lib/clone-source.sh`：`clone_kind`（地址原样 / 本地检出 / 带着用户名或令牌的不写 / 后面带着 ? 或 # 的不写）和 `clone_failed_note`。走查、演示、清单三份都从它取，自己不留判断——演示脚本原来没有这一份。clone 失败而地址不进输出时不收 git 的报错，改收一句；地址本来就可以写时报错照收。清单结尾自己核对第 11、12 步克隆到的提交（各自最后一行 RESULT 里的 repo）是不是被测的提交：对不上多算一步不一致，没读到只说一声，设了 `ACCEPT_CLONE_URL` 时不比。soak-20.sh 收之前没数到引擎时，RESULT 行后面也带上那句话。测试先红后绿：第一版对着返修之前的脚本 " + F["red3"] + "；实现之后三个文件 " + F["green5"] + "（之后又多 1 条）；全量 404 → 423。\n\n" +
         "**变异和全量（作者；`" + H8 + "` 的干净检出 " + F["checkout"] + "；`/tmp/r38-run/mutate-r38b.py`）。** 四批共 " + str(tot[0]) + " 项：作者的老批 27 项原样重跑（KILLED " + str(F["mut_a"][1]) + "、SURVIVED " + str(F["mut_a"][2]) + "、SKIPPED " + str(F["mut_a"][3]) + "），审查者的老批 21 项原样重跑（KILLED " + str(F["mut_b"][1]) + "、SURVIVED " + str(F["mut_b"][2]) + "、SKIPPED " + str(F["mut_b"][3]) + "——它存活的 3 项里 R12 现在变红，R02、R11 的写法变了、跳过，按新写法重做的是 N02、N38），新批 39 项（KILLED " + str(F["mut_c"][1]) + "、SURVIVED " + str(F["mut_c"][2]) + "、SKIPPED " + str(F["mut_c"][3]) + "），对照 1 项（六个脚本还原成 `61fb02bc`、删掉 clone-source.sh：" + F["mut_r00_tail"] + "）。跳过的 " + str(len(stale_a) + len(stale_b)) + " 项都是写法变了的，意思都重做进了新批。全量 " + F["pytest"] + "；" + F["mc"] + "。\n\n" +
         "**重跑（作者；第三遍；`/tmp/r38-run/rerun-3.sh`，去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR）。** 第二批跑了三遍：第一遍在 `8bbd5bc7` 上，被测提交自己带着一条红的全量，清单起到第 1 步就停了；第二遍在 `e1de334c` 上四段都跑完了，清单第 8 步不一致（下面一段），那一遍的数不用（" + M26 + "/rerun-2-prev-*、rerun-accept-2-prev/、rerun-soak-2-prev/）；第三遍在 `" + H8 + "` 上（下面各段的数都是它的）：" + "；".join(F["h_key"][k] for k in ("mut", "a3", "full", "acc", "soak")) + "。20 单元：" + F["soak_units"][1] + "/" + F["soak_units"][0] + "，" + F["soak_secs"] + " 秒；暖场 " + F["warmup"] + " 秒回 PONG；正常单元 17 个：结果文件 " + F["file_lo"] + " 到 " + F["file_hi"] + " 秒落盘、中位数 " + F["file_med"] + " 秒，单元总耗时 " + F["total_lo"] + " 到 " + F["total_hi"] + " 秒、中位数 " + F["total_med"] + " 秒；三次中断：" + sents + "；收引擎那一行「" + F["cleanup"] + "」，" + F["soak_result"] + "。入库的清单整遍：" + same() + "，accept rc=0；" + F["acc_end"] + "；清单自己核对的两行：「" + F["acc_check"][0] + "」「" + F["acc_check"][1] + "」；第 11 步 clone " + F["w_clone_s"] + " 秒、第 12 步 clone " + F["d_clone_s"] + " 秒；走查、演示、清单的输出里没有被测检出的路径（入库脚本查过，" + str(len(F["leak_files"])) + " 个文件里有）。\n\n" +
         "**第二遍查出来的（12:49–12:56，提交 `fa85326b`；产品代码、安装器、教程没动）。** 第二遍的清单 11 步一致、1 步不一致：第 8 步 fresh-boot（在第 10 步故障注入要用的那一套试验目录里）`A3=FAIL A3-reason=judged`，第 10 步因此没有跑。读会话文件（`scripts/fresh_boot_evidence.py` 的诊断脚本 m26/patches/a3-diag.py）：Chief 的开场在 12:43:29（「你好！我是 Chief，你的首席管家 Bot」），首条人类消息在 12:43:31，剧本重启引擎后 12:44:23 用英语问「who are you」，它答「I'm Chief, your Chief of Staff Bot」。旧判据把首条人类消息之后第一句带「chief of staff」的消息当成迟到的开场。改法：那之前 Chief 已经开过场（有文字的一条 assistant 消息）就不判 FAIL，交给第二锚；没开过场的仍是 FAIL。测试先红后绿（" + F["red4"] + " → " + F["green6"] + "；三个文件）；对着那一遍会话文件重判，旧判据 " + F["prev"]["rejudge_old"] + "、修好的 " + F["prev"]["rejudge_new"] + "；变异 4 项都变红；全量 423 → 426。记 K-080、幻觉日志 H-199。\n\n"
         "**作者出的错（返修这一段）。** 幻觉日志新增四条（H-196 到 H-199，共 199 条）：返修的新测试自己的毛病一批（实现之前查出，没有进库）；载体和流程的错一批（模板字符串里写了美元符加花括号、误发一个空的工具调用、变异脚本取老清单取了两遍才对、凭证扫描报 1 行命中没停下来判断就提交了——命中的是审查者笔记里引的假令牌）；提交审查者笔记之后没有重生成 m26 的 SHA256SUMS、没跑文档守卫就起了第二批，全量带着一条红，白跑约 17 分钟——补清单成 `e1de334c` 后重跑（第二遍），又被开场判据的假 FAIL 拦下（下一条 H-199）；再修判据（`fa85326b`）之后第三遍整套重来，上面的数都是第三遍的；开场判据把回答当成迟到的开场（H-199，见上一段）。\n\n" +
         "**复核（返修之后另请的一位只读审查者）。** @@LOG_RECHECK@@", "LOG 第 38 轮的只读审查、返修、数、重跑")
OUT["work/LOG.md"] = s

for rel, text in OUT.items():
    print(rel, "改后", len(text.split("\n")), "行")
print("\n".join(log))
if not WRITE:
    print("干跑：没有写")
    sys.exit(0)
for rel, text in OUT.items():
    (REPO / rel).write_text(text, encoding="utf-8")
print("已写入", len(OUT), "个文件")
