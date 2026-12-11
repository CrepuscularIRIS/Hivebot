#!/usr/bin/env python3
"""第 37 轮返修的文档补丁 f1：只读审查不阻塞的 6、7、8、9、10、11 条里不依赖重跑结果的部分。
用法：python3 docs-r37f1.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
EV = REPO / "work/p10-product-polish/evidence"
BT = chr(96)
M24 = "`m24-criteria-residue-2026-12-11`".replace("`", BT)
out = {}


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:50])
    return t.replace(old, new)


def after_line(t, startswith, new_line):
    L = t.split("\n")
    i = [k for k, l in enumerate(L) if l.startswith(startswith)]
    assert len(i) == 1, (startswith, i)
    L.insert(i[0] + 1, new_line)
    return "\n".join(L)


def before_heading(t, heading, new_block):
    L = t.split("\n")
    i = [k for k, l in enumerate(L) if l.startswith(heading)]
    assert len(i) == 1, (heading, i)
    L[i[0]:i[0]] = new_block.split("\n")
    return "\n".join(L)


# 6 五个证据页补「第 37 轮已修」
p = EV / "m3-soak-20-2026-12-08/README.md"; t = p.read_text(encoding="utf-8")
t = after_line(t, "> 第 36 轮只读审查（合并前）指出：上面「中位数 12.3 秒」把两个量拼成了一句",
               "> 第 37 轮补记：K-069、K-070、K-072 都改了（PR #68）；20 单元在 `9a737779` 上重跑 20/20（634.0 秒），脚本印的中位数现在和 `soak.json` 复算的一样。见 `" + M24 + "/README.md`。")
out[p] = t

p = EV / "m1-main-path-2026-12-09/README.md"; t = p.read_text(encoding="utf-8")
t = after_line(t, "> 第 36 轮只读审查（合并前）指出：和这一处有关的测试还有三处没钉住",
               "> 第 37 轮补记：K-071 那 10 项（含这三处）都补了测试——审查者那 45 项变异在 `6a1b916f` 上复跑全红（只读审查者自己复跑的，见 `" + M24 + "/reviews/`）。主路径走查另修了收尾（K-074）、删了默认群名（K-072）。")
out[p] = t

p = EV / "m21-independent-rerun-2026-12-10/README.md"; t = p.read_text(encoding="utf-8")
t = before_heading(t, "## 作者的重跑（都没有过）",
                   "> 第 37 轮补记：上表最后一条（K-070）改了（PR #68），20 单元在 `9a737779` 上重跑 20/20；见 `" + M24 + "/README.md`。\n")
out[p] = t

p = EV / "m22-criteria-race-fix-2026-12-10/README.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("| 3 | 测试没钉住的几处（它 45 项变异里存活 10 项）")]
assert len(i) == 1
j = i[0] + 1
while j < len(L) and L[j].startswith("|"):
    j += 1
L[j:j] = ["", "> 第 37 轮补记：K-069 到 K-072（上表第 3、4、5 条里要动判据和测试的）都改了（PR #68）；审查者存活的 10 项变异现在全红——它自己在 `6a1b916f` 上复跑的（`" + M24 + "/reviews/`）。"]
out[p] = "\n".join(L)

p = EV / "m23-post-merge-regression-2026-12-11/README.md"; t = p.read_text(encoding="utf-8")
t = after_line(t, "- 没有修（记成 K-073）：修法是和 K-068 一样——等到页面里出现「Installed plugins」再读",
               "  - 更正（第 37 轮只读审查指出）：上一句写的修法和实际修的不一样。实际等的是我们那一行插件的描述「record-keeping plugin」出现再读（标题「Installed plugins」比列表先出来，等它不够）；R1 另要求预设卡片至少一张。见 `" + M24 + "/README.md`。")
out[p] = t

# 7 m24 README：green-1 那一遍有两条红；11 入库的 mutate-r37.py 不是当时跑第一批的那一版
p = EV / "m24-criteria-residue-2026-12-11/README.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "先红的输出在 `tdd/`（`red-1.txt` 到 `red-7.txt`，绿的在 `green-*.txt`）。",
        "先红的输出在 `tdd/`（`red-1.txt` 到 `red-7.txt`；绿的在 `green-*.txt`，其中 `green-1-first-batch.txt` 那一遍还有 2 条红——`median()` 的行为测试和 `engine_pids_test` 里 `soak-20.sh` 那一项，`green-2-first-batch.txt` 才全绿）。")
t = rep(t, "| `patches/` | 这一轮的补丁脚本、变异脚本、读数脚本、驱动的副本 |",
        "| `patches/` | 这一轮的补丁脚本、变异脚本、读数脚本、驱动的副本。**入库的 `mutate-r37.py` 不是在 `9a737779` 上跑第一批时的那一版**：锚点后来刷新过（文件头 `WAIT_R1`、`WAIT_R2` 两个常量是第一版的旧锚点，已经没人用），在 `9a737779` 上不能原样复现；R06、R09 两个编号空着，当时为什么空着没有记录（只读审查指出） |")
out[p] = t

# 8 PLAN 里的变异数；9 验收表少一个句号
p = REPO / "work/p10-product-polish/PLAN.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "变异 242 项全红（按被测提交分四批）", "不同的变异 109 项全红（按被测提交分四批重跑；入库的 KILLED 共 259 行）")
out[p] = t

p = REPO / "docs/product/ACCEPTANCE.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "证据 `m17-xvfb-reap-2026-12-10`第 37 轮合并前", "证据 `m17-xvfb-reap-2026-12-10`。第 37 轮合并前")
out[p] = t

# 10 幻觉日志两句
p = REPO / "docs/product/AI-HALLUCINATION-LOG.md"; t = p.read_text(encoding="utf-8")
a = "`git worktree move` 挪到 `/tmp/bot-wt/r37`；主工作区没变，没有留下东西 |"
b = "`git worktree move` 挪到 `/tmp/bot-wt/r37`；主工作区的文件没变，但空目录 `origin/` 留在了主仓里（git status 不显示空的未跟踪目录），只读审查指出之后才删掉（H-181） |"
t = rep(t, a.replace("`", BT), b.replace("`", BT))
a = "page-wait 的库先写、测试后写（4 条行为测试在实现之前就是绿的）"
b = "page-wait 的库先写、测试后写（4 条行为测试是库写完之后才补的，没有先红）"
t = rep(t, a, b)
out[p] = t

for p, t in out.items():
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(p.relative_to(REPO), "ok")

