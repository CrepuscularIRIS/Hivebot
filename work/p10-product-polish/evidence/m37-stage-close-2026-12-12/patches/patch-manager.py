#!/usr/bin/env python3
"""把经理（manager-r46d）交回的两份文件改准之后放进树：work/p10-product-polish/STAGE-REPORT-2026-12-12.md、work/HANDOFF.md（替换 2026-11-18 那一版）。
每一处替换都断言锚点恰好出现一次（写明次数的除外）。原件在 /tmp/r45-manager/，不动。"""
import io
R = "/tmp/bot-wt/r46/"
def load(p): return io.open("/tmp/r45-manager/" + p, encoding="utf-8").read()
def rep(s, old, new, n=1):
    old, new = old.replace("¤", chr(96)), new.replace("¤", chr(96))      # 这份脚本写在 JS 的模板字符串里，反引号写成 ¤
    assert s.count(old) == n, (old[:40], s.count(old), n)
    return s.replace(old, new)
def after_line(s, key, new):
    ls = s.split(chr(10)); i = [k for k, l in enumerate(ls) if l.startswith(key)]; assert len(i) == 1, (key, len(i))
    return chr(10).join(ls[:i[0] + 1] + [new] + ls[i[0] + 1:])
# ---------------- 阶段报告
s = load("STAGE-REPORT.md"); assert s.count(chr(10)) == 207, s.count(chr(10))
s = after_line(s, "> **简称**：", "> **作者的更正（2026-12-12，PR #80 的第二个提交）**：经理交回之后，作者核对了它的行号引用和数（35 处行号引用，已知缺陷和证据目录的条数，测试文件数，goal 编号，PLAN 各行号），内容都对得上。改了下面几处，都写明了是作者改的：§3.2 的三行读数（经理写这份报告的时候，483 条整遍全过的那一遍还没有跑，读数现在在 m37 的 premerge/ 下）；§3.2「其余 35 个由文档守卫管」是经理写错的（实为 51 个目录里 48 个带清单、3 个是清点报告）；§3.2 幻觉日志的条数（第二个提交之后 294 条）；§6 的轮数（当前 goal 用了 13 轮）；§5 末尾那四处不一致加了处置。经理标「未核实」而作者手里有实证的几件（PR #80 开着、goal 的状态、483 passed、42 passed），两份文件里都改成了实测。")
s = rep(s, "有原样输出的整遍读数两份：", "有原样输出的整遍读数三份：¤ba8a23b7¤（PR #80 的第一个提交）的干净检出上 ¤483 passed, 11 subtests passed in 217.19s (0:03:37)¤（18:49:45 起跑、18:53:29 收；提交之后才跑的，作者补；¤evidence/m37-stage-close-2026-12-12/premerge/pytest.txt¤）；")
s = rep(s, "¤evidence/m37-stage-close-2026-12-12/pytest.txt¤、¤pytest-first.out¤ |", "¤evidence/m37-stage-close-2026-12-12/premerge/pytest.txt¤、¤pytest.txt¤、¤pytest-first.out¤ |")
s = rep(s, "这份检出里没有 483 passed 的原样输出 | 提交 ¤ba8a23b7¤ 的说明；**未核实** |", "原样输出在提交之后才有（18:53:29 收）：¤483 passed, 11 subtests passed in 217.19s¤（作者补） | ¤evidence/m37-stage-close-2026-12-12/premerge/pytest.txt¤ |")
s = rep(s, "提交说明写四个一起 ¤42 passed¤，原样输出不在这份检出里（未核实）", "四个一起 ¤42 passed in 2.42s¤（作者补：¤evidence/m37-stage-close-2026-12-12/premerge/doc-guards.txt¤）")
s = rep(s, "m37 入库后是 48 个；其余 35 个由文档守卫管", "m37 入库后是 48 个；证据目录一共 51 个，另 3 个（¤base-eval¤、¤product-audit¤、¤product-audit-047¤）是清点报告、没有清单（经理原稿写「其余 35 个由文档守卫管」，作者更正）")
s = rep(s, "| AI 幻觉日志 | 288 条、五类（提交说明：工具误用 95、判据写错 92、事实记错 66） | ¤docs/product/AI-HALLUCINATION-LOG.md¤ 第 2 节；提交 ¤ba8a23b7¤ 的说明 |", "| AI 幻觉日志 | 294 条、五类（第二个提交之后：工具误用 97、判据写错 93、事实记错 69；作者按第二个提交更正） | ¤docs/product/AI-HALLUCINATION-LOG.md¤ 第 2 节 |")
s = rep(s, "当前这个 goal 用掉了多少轮从文件里看不出（未核实）", "当前这个 goal 到 2026-12-12 19:10 用了 13 轮（作者补）")
s = rep(s, "文件现在是 85 行、最大编号 K-086。", "文件现在是 85 行、最大编号 K-086（作者在第二个提交里改准了）。")
s = rep(s, "## 6. 风险", "**处置（作者，第 45 轮第二个提交）。** 第 1、3、4 条已改：¤work/LEARNINGS.md¤ 的冲突标记去掉了（保留「T32b 返修」那一节，去掉一条重复的要点）；ACCEPTANCE 的 pytest 行指到 ba8a23b7 那一次的读数；PLAN 的基座行和文档表改准。第 2 条：ACCEPTANCE 那一处加了一句说明（那个文件在 PR #29 里，没并进主线）；证据页里的三处引用是历史记录，不动；并不并 PR #29 仍是第 7 节第 9 条。" + chr(10) + chr(10) + "## 6. 风险")
io.open(R + "work/p10-product-polish/STAGE-REPORT-2026-12-12.md", "w", encoding="utf-8").write(s.replace("¤", chr(96)))
print("阶段报告", s.count(chr(10)), "行")
# ---------------- 交接
h = load("HANDOFF.md"); assert h.count(chr(10)) == 151, h.count(chr(10))
h = after_line(h, "> **简称**：", "> **作者的更正（2026-12-12，PR #80 的第二个提交）**：经理标「未核实」而作者手里有实测的三件（PR #80 开着、goal 在第 13 轮、最近一次整遍全过的读数）按实测改了；待办第 1、8 条跟着改；阶段报告的文件名改成带日期的。其余照经理的原稿。")
h = rep(h, "PR #80 在 GitHub 上是开着还是已经合并，没有联网查（未核实）；本地看到的 ¤origin/main¤ 还停在 ¤f86ad56a¤。", "PR #80 开着（2026-12-12 19:50 查：OPEN；合并之后的状态看 ¤work/LOG.md¤ 第 45 轮末尾和 PLAN 第 45 轮那一行）；本地看到的 ¤origin/main¤ 是 ¤f86ad56a¤。")
h = rep(h, "按 PLAN 它后面还有只读审查整段分支、阶段报告和这一份交接。", "按 PLAN 它后面还有只读审查整段分支、阶段报告和这一份交接——这三样都在第二个提交里。")
h = rep(h, "只读审查整段分支、阶段报告、这一份交接都还没进去；是否已合并未核实", "只读审查整段分支（review46-1：通过，九条不阻塞都已处置）、阶段报告、这一份交接都在第二个提交里；合并和合并后的回测还没做")
h = rep(h, "现在是否还开着，从文件里核实不了（未核实）；接手后在主会话用 get_goal 看一眼", "2026-12-12 19:10 查是 active，已用 13 轮；接手后在主会话用 get_goal 再看一眼")
h = rep(h, "最近一次有原样输出的整遍是 ¤f86ad56a¤ 上 ¤478 passed, 11 subtests passed¤（加 K-086 那条守卫之前） | ¤ACCEPTANCE.md:105¤；¤evidence/m37-stage-close-2026-12-12/pytest.txt¤ |", "最近一次有原样输出的整遍是 ¤ba8a23b7¤（PR #80 的第一个提交，合并之前的预跑）上 ¤483 passed, 11 subtests passed in 217.19s¤ | ¤ACCEPTANCE.md:105¤；¤evidence/m37-stage-close-2026-12-12/premerge/pytest.txt¤ |")
n = h.count(chr(96) + "STAGE-REPORT.md" + chr(96)); assert n >= 1, n
h = h.replace(chr(96) + "STAGE-REPORT.md" + chr(96), chr(96) + "STAGE-REPORT-2026-12-12.md" + chr(96)); print("文件名改了", n, "处")
h = rep(h, "1. **收完 PR #80**：只读审查整段分支 → 合并 → 合并后回测 → m37 重出，PLAN 第 45 轮那一行打勾（¤PLAN.md:133¤）。", "1. **收完 PR #80**：合并 → 合并后回测 → 把读数并进 ¤work/LOG.md¤ 和这一份，PLAN 第 45 轮那一行打勾（¤PLAN.md:133¤）。只读审查、阶段报告、这一份交接都已在第二个提交里。")
h = rep(h, "六份文档逐节独立审查；修 ¤work/LEARNINGS.md¤ 里没解决的冲突标记（148、158、160 行）和 ¤work/p10-product-polish/classroom/START-HERE.md¤ 的 4 处悬空引用（那个文件不在主线）；补上一目标遗留的 C27 到 C37", "六份文档逐节独立审查；补上一目标遗留的 C27 到 C37")
h = rep(h, "（¤PLAN.md:83¤）。\n\nPLAN 里还开着", "（¤PLAN.md:83¤）。（¤work/LEARNINGS.md¤ 的冲突标记第二个提交已去掉；¤classroom/START-HERE.md¤ 在 PR #29 里、不在主线，ACCEPTANCE 那一处加了说明，证据页里的引用是历史记录。）\n\nPLAN 里还开着")
io.open(R + "work/HANDOFF.md", "w", encoding="utf-8").write(h.replace("¤", chr(96)))
print("交接", h.count(chr(10)), "行")
