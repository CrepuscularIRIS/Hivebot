"""复核（通过）提的 9 条不阻塞的处理：都是文字。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
EV = "work/p10-product-polish/evidence/"
M22, M21 = EV + "m22-criteria-race-fix-2026-12-10/", EV + "m21-independent-rerun-2026-12-10/"
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for item in pairs:
        old, new = item[0], item[1]; n = item[2] if len(item) > 2 else 1
        c = s.count(old)
        if c == 0 and s.count(new) >= 1:
            print("   already applied:", rel, old[:30]); continue
        assert c == n, (rel, c, n, old[:50]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
T1, T2 = sys.argv[2], sys.argv[3]
PHRASE_OLD = "成员交活之后 Chief 把这一轮走完了"
PHRASE_NEW = "成员交活之后 Chief 在这个群的会话记录里回过话"
patch("docs-public/RELEASE-NOTES.md", [
    ("AI 幻觉日志这一轮新增五条（H-155 到 H-159，共 159 条）：", "AI 幻觉日志这一轮新增九条（H-155 到 H-163，共 163 条）："),
    ("一个更正提交的说明里写了当时还不成立的「全量 356 passed」。", "一个更正提交的说明里写了当时还不成立的「全量 356 passed」；只读审查之后记四条（H-160 到 H-163）：把单元耗时的中间一个写成了结果文件落盘时间的中位数，把一句界面上不显示的静默话写成了用户看得到的收尾，返修和复核时查出的两批文档小错。"),
    ("**没做的**：这一版（第 35、36 轮的提交）还没有请人审；20 单元和演示的重跑都是作者做的；",
     "**没做的**：20 单元和演示的重跑都是作者做的；只读审查指出的、要动判据脚本和测试的几处（K-069 到 K-072）留到下一轮；"),
    ("判据看的是「" + PHRASE_OLD + "」，不是「用户在群里看得到 Chief 出声」。", "判据看的是「" + PHRASE_NEW + "」（回那句静默话也算），不是「用户在群里看得到 Chief 出声」。"),
])
patch("work/LOG.md", [
    ("判据口径不动（成员交活之后 Chief 把这一轮走完就算）", "判据口径不动（" + PHRASE_NEW + "就算，回那句静默话也算）"),
    ("**没做的。** 这一版（第 35、36 轮）还没有请人审；重跑都是作者做的；",
     "**没做的。** 重跑都是作者做的；只读审查指出的、要动判据脚本和测试的几处（K-069 到 K-072）这一版没有改；"),
    ("- 更正记 H-160 到 H-162（共 162 条）。",
     "- 更正记 H-160 到 H-162（共 162 条）。\n"
     "- **复核（" + T1 + "，review-r36 在原会话里复核 `8ec3b738`）。** **通过**：必改 0 条、不阻塞 9 条（`m22/reviews/recheck-1.md`）。18 处都改到了，计数都对，没有不该进公开仓的东西。9 条都改了：「还没有请人审」有三处没跟着改；m22 的 README 引了一个不存在的文件名、`patches/` 清单漏了一个脚本；发布说明里幻觉日志的条数没更新；「" + PHRASE_OLD + "」说过头（判据只数交活之后群里有没有 Chief 的回话）；K-069 漏说 `med()` 也用在「后半段有没有变慢」那一步；两遍六次中断的范围是 4.1 到 8.6 秒（我写成 4.6）；「应用 0」只有作者自述、没有记进输出。两处文档串（可改可不改）没有动。**做这批更正时又出的一次错**：补丁脚本我只数了它打印的「ok」行（接了管道），它中途断言失败我没看到，其余步骤没跑，却照常提交并推送了 `67327e8d`（只有发布说明那一份落了地）；回看输出发现，由下一个提交补上，不改写历史。记 H-163（共 163 条）。"),
])
patch("docs/product/AI-HALLUCINATION-LOG.md", [
    ("第 36 轮五条，返修三条；", "第 36 轮五条，返修四条；"),
    ("| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 54 |", "| 工具误用 | 命令、沙箱、脚本载体用错，白跑或读出错数；改完文档不回读 | 55 |"),
    ("| 改成看「" + PHRASE_OLD + "」，文件名只记读数（K-064）", "| 改成看「" + PHRASE_NEW + "」，文件名只记读数（K-064）"),
])
p = R / "docs/product/AI-HALLUCINATION-LOG.md"; L = p.read_text(encoding="utf-8").split("\n")
idx = [i for i, l in enumerate(L) if l.startswith("| H-162 |")]; assert len(idx) == 1 and not any(l.startswith("| H-163 |") for l in L)
ROW = ("| H-163 | 第 36 轮 | 工具误用 | 返修（`8135dd22`、`8ec3b738`）自己带进来一批小错，复核时被指出：三处「这一版还没有请人审」没跟着改，和同一页新加的「只读审查」一段矛盾；证据页引了一个不存在的文件名（`mutation-after-rework.txt`，实际是 -mine 和 -reviewer 两份）、`patches/` 清单漏了 `fill-r1.py`；发布说明里幻觉日志的条数停在 159、没提新记的三条；"
       "把判据说成「成员交活之后 Chief 把这一轮走完了」，其实判据只数交活之后群里有没有 Chief 的回话；K-069 写「不影响通过与否」，漏了 `med()` 也用在「后半段有没有变慢」那一步；两遍六次中断的范围写成 4.6 到 8.6 秒（验收子代理那一遍是 4.1、8.2、6.6 秒）；「应用 0」只有作者自述、没有记进输出，却写得像有读数；做这次更正的时候，把补丁脚本接进了管道（grep -c），脚本中途断言失败我没看到，提交并推送了一个只改了一半的提交（`67327e8d`，只有发布说明那一份落了地），由下一个提交补上 | "
       "改完一处没有顺着查同一句话的其它出处；填完数、换完文件名没有回读；写「走完了」「不影响」这类概括之前没有回到判据脚本核它到底数什么 | "
       "只读审查者复核返修提交；半截提交是回看输出发现的 | 都已更正（没有动判据脚本） | 概括判据时照脚本的原话写；改完一句话要全文搜同一句的其它出处 |")
L[idx[0] + 1:idx[0] + 1] = [ROW]
print("ok insert HALL H-163")
if WRITE: p.write_text("\n".join(L), encoding="utf-8")
patch("docs/product/KNOWN-ISSUES.md", [
    ("不是真的中位数；不影响通过与否 | 未修。", "不是真的中位数；「后半段有没有变慢」那一步也拿它比（前后两半各取时间顺序的中间一个，门槛是后一半超过前一半的 3 倍再加 30 秒），同样不是真的中位数——第 36 轮那一遍换成真中位数也一样过（10.8 秒对 13.3 秒） | 未修。"),
    ("已过的几遍里三次中断都落在 worker 开工后 4.6 到 8.6 秒，结论不受影响 |", "验收子代理那一遍和修后那一遍的六次中断都落在 worker 开工后 4.1 到 8.6 秒之间，结论不受影响 |"),
])
patch("docs/product/DEMO-SCRIPT.md", [
    ("自动版的判据看的也是这一步走没走完。", "自动版的判据看的是成员交活之后 Chief 在群里的会话记录里回过话（回那句不显示的标记也算）。"),
])
patch(M21 + "README.md", [
    ("成员交活之后 Chief 把这一轮走完就算（回话，或者回那句静默话）", PHRASE_NEW + "就算（回那句静默话也算）"),
    ("已过的几遍里三次中断都落在 worker 开工后 4.6 到 8.6 秒，结论不受影响", "验收子代理那一遍（4.1、8.2、6.6 秒）和修后那一遍（4.6、8.2、8.6 秒）的六次中断都落在 worker 开工后 4.1 到 8.6 秒之间，结论不受影响"),
])
patch(M22 + "README.md", [
    ("这一版还没有请人审。", "这一版经过只读审查一次（不通过 → 返修 → 复核通过，见「只读审查」一节）。"),
    ("应用 0 是跑完之后数的；", "应用 0 是作者跑完之后数的，没有记进输出；"),
    ("（`reviews/mutation-after-rework.txt`，入库的 24 项", "（入库的 24 项"),
    ("`docs4.py`、`fix-r1.py` |", "`docs4.py`、`fix-r1.py`、`fix-r2.py` |"),
    ("`reviews/` | 只读审查者的报告、它做的 45 项变异的记录和脚本、它在干净检出上重跑入库变异的输出；返修后作者在干净检出上重跑两份变异的记录、全量测试的输出 |",
     "`reviews/` | 只读审查者的报告（`review-1.md`）和复核结论（`recheck-1.md`）、它做的 45 项变异的记录和脚本、它在干净检出上重跑入库变异的输出；返修后作者在干净检出上重跑两份变异的记录（`mutation-after-rework-mine.txt`、`mutation-after-rework-reviewer.txt`）、全量测试的输出（`pytest-after-rework.txt`，第一行写着被测的树） |"),
])
LINES = [
    "",
    "**复核（" + T1 + "，同一位审查者，审 `8ec3b738`）**：**通过**，必改 0 条、不阻塞 9 条（`reviews/recheck-1.md`）。它核过：必改 1、2 的 18 处都改到了，数和它复算的一致；不阻塞 5 到 10 的处理都对；计数 162 条、71 条、356 条都对；新增的行模式扫描无命中。9 条不阻塞都改了（都是文字；两处文档串可改可不改，没有动）：",
    "",
    "- 三处「还没有请人审」没跟着改（发布说明、work/LOG.md、本页一句话结论）——改了。",
    "- 本页引了一个不存在的文件名 `reviews/mutation-after-rework.txt`——去掉（实际是 -mine 和 -reviewer 两份）。",
    "- 本页 `patches/` 清单漏了 `fill-r1.py`——补上。",
    "- 发布说明里幻觉日志的条数停在 159——改成 163 条并写明新记的几条。",
    "- 「成员交活之后 Chief 把这一轮走完了」说过头：判据只数交活之后群里有没有 Chief 的回话——四处改成「在这个群的会话记录里回过话」。",
    "- K-069 写「不影响通过与否」不对：`med()` 也用在「后半段有没有变慢」那一步——补上，并写明第 36 轮那一遍换成真中位数也一样过。",
    "- 中断时刻的范围写成 4.6 到 8.6 秒，验收子代理那一遍有 4.1 秒——改成 4.1 到 8.6 秒（六次）。",
    "- 「应用 0 是跑完之后数的」没有记进输出——写明只有作者自述。",
    "",
    "它没核的：全量 pytest（入库的 `pytest-after-rework.txt` 原先没写被测的树，已补一行）；「守卫 80 passed」；45 项变异没有全重跑（在新头上抽了 4 项，结果一致）；K-072 第 ③ 点仍是按源码推的。",
    "",
]
p = R / (M22 + "README.md"); L = p.read_text(encoding="utf-8").split("\n")
idx = [i for i, l in enumerate(L) if l.startswith("## 没做的")]; assert len(idx) == 1 and not any("同一位审查者，审" in l for l in L)
L[idx[0]:idx[0]] = LINES
print("ok insert m22 README recheck section")
if WRITE: p.write_text("\n".join(L), encoding="utf-8")
# 全量输出补一行被测的树
p = R / (M22 + "reviews/pytest-after-rework.txt"); s = p.read_text(encoding="utf-8")
assert not s.startswith("# 被测的树") and "356 passed, 3 subtests passed in 195.44s" in s
HEAD = "# 被测的树：8135dd22（跑的时候工作区没有未提交的改动；2026-12-10 23:39 前后起跑，3 分 15 秒）。这一行是复核之后补的，下面的输出原样。\n"
print("ok pytest header")
if WRITE: p.write_text(HEAD + s, encoding="utf-8")
