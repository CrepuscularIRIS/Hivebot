"""第 36 轮文档补丁（第一段）：KNOWN-ISSUES、ACCEPTANCE、PLAN、RELEASE-NOTES、AI 幻觉日志。"""
import re, sys
from pathlib import Path
exec(open("/tmp/r36-run/readings.py").read())
exec(open("/tmp/r36-run/docs1-const.py").read())

def patch(rel, pairs, extra=()):
    p = R / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:50])
        s = s.replace(old, new)
    for fn in extra: s = fn(s)
    print("ok", rel, len(pairs) + len(extra))
    if WRITE: p.write_text(s, encoding="utf-8")

ki_rows = lambda s, rows: s
def ki_move(s):
    lines = s.split("\n")
    gone = [l for l in lines if l.startswith("| K-067 |") or l.startswith("| K-068 |")]
    assert len(gone) == 2, len(gone)
    lines = [l for l in lines if not (l.startswith("| K-067 |") or l.startswith("| K-068 |"))]
    i = lines.index("## 四、说明")
    j = i - 1
    while not lines[j].startswith("| K-"): j -= 1
    lines[j + 1:j + 1] = [K067_ROW, K068_ROW]
    return "\n".join(lines)

hall = (R / "docs/product/AI-HALLUCINATION-LOG.md").read_text(encoding="utf-8")
def hall_counts(s):
    for cat, old, new in (("结论下早了", "21", "22"), ("判据写错", "56", "57"), ("工具误用", "51", "53")):
        pat = re.compile(r"^(\| " + cat + r" \|[^\n]*\| )" + old + r"( \|)$", re.M)
        assert len(pat.findall(s)) == 1, cat
        s = pat.sub(lambda m: m.group(1) + new + m.group(2), s)
    lines = s.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith("| H-154 |")]
    assert len(idx) == 1
    lines[idx[0] + 1:idx[0] + 1] = HALL_ROWS
    return "\n".join(lines)

plan = (R / "work/p10-product-polish/PLAN.md").read_text(encoding="utf-8")
m = re.search(r"^- \[x\] AC-10（第 35 轮）：.*$", plan, re.M)
assert m and "这一轮的 PR 没有合并" in m.group(0)
PLAN_NEW_LINE = ("- [x] K-067、K-068（第 36 轮）：查清是判据自己的两处竞态，不是环境差异；修掉之后重跑通过（`evidence/m22-criteria-race-fix-2026-12-10/`）："
                 "20 单元 " + SOAK_READING + "；演示 3 遍 " + DEMO_READING + "。重跑仍是作者做的；这一版（第 35、36 轮）的 PR 还没有请人审。")
def plan_add(s):
    return s.replace(m.group(0), m.group(0) + "\n" + PLAN_NEW_LINE, 1)

patch("docs/product/KNOWN-ISSUES.md", [
    ("更新到 2026-12-10（第 35 轮；", "更新到 2026-12-10（第 36 轮；"),
    ("第 35 轮新增 K-063 到 K-068）", "第 35 轮新增 K-063 到 K-068；第 36 轮修掉 K-067、K-068）"),
], [ki_move])
patch("docs/product/ACCEPTANCE.md", [
    ("第二遍 Chief 90 秒内没回 PONG）——这两遍既不能当通过，也不能说明产品不稳；**修好之后 20 单元还没有一遍跑完的记录**（`m21-independent-rerun-2026-12-10/rerun*`） | `m3-soak-20-2026-12-08/`、`m21-independent-rerun-2026-12-10/` |",
     "第二遍发话后 34 秒就判了没回 PONG，离 90 秒的上限还远）——这两遍既不能当通过，也不能说明产品不稳。**第 36 轮查清是判据自己的两处竞态（K-067），修掉之后重跑**" + RERUN_SOAK + "（`m22-criteria-race-fix-2026-12-10/`） | `m3-soak-20-2026-12-08/`、`m21-independent-rerun-2026-12-10/`、`m22-criteria-race-fix-2026-12-10/` |"),
    ("这次负载在 14 上下，之前十几遍负载 7 上下没出现过），**还没修**（K-068）。",
     "这次负载在 14 上下，之前十几遍负载 7 上下没出现过）。第 36 轮修掉（K-068）；修后作者重跑演示 3 遍" + RERUN_DEMO + "（`m22-criteria-race-fix-2026-12-10/`）。"),
    ("作者重跑时又撞见两处（K-067、K-068，未修）", "作者重跑时又撞见两处（K-067、K-068），第 36 轮修掉、重跑通过（仍是作者自己跑的）"),
    ("第 35 轮修判据之后的重跑是作者做的", "第 35、36 轮修判据之后的重跑都是作者做的"),
    ("作者重跑的输出。\n",
     "作者重跑的输出。\n- 证据 `m22-criteria-race-fix-2026-12-10/`：K-067、K-068 的查清与修复——先写测试看红的输出、变异记录、在真引擎上量「会话尾什么时候到」的探针、第一版两处错的那一遍重跑输出、修好之后重跑 20 单元和演示 3 遍的输出。\n"),
])
patch("work/p10-product-polish/PLAN.md", [
    ("第 35 轮 67 条（最大编号是 K-068）", "第 35 轮 67 条（最大编号是 K-068），第 36 轮修掉 K-067、K-068（仍是 67 条）"),
], [plan_add])
patch("docs-public/RELEASE-NOTES.md", [
    ("（建群后读群名读错了，K-068，未修）", "（建群后读群名读错了，K-068，第 36 轮修掉，见上一节）"),
    ("20 单元两次都停在暖场（K-067，未修）", "20 单元两次都停在暖场（K-067，第 36 轮修掉，见上一节）"),
    ("20 单元判据暖场的时限在模型慢的时候会误报（K-067，未修）；主路径判据建群后读群名只读一次、读错了就整遍不过（K-068，未修）；",
     "20 单元判据暖场的时限在模型慢的时候会误报（K-067）；主路径判据建群后读群名只读一次、读错了就整遍不过（K-068）——这两条第 36 轮修掉了，见上一节；"),
    ("## 2026-12-10 · 换一个人从头复跑三个稳定性判据", RN_NEW + "## 2026-12-10 · 换一个人从头复跑三个稳定性判据"),
    ("新增六条（H-149 到 H-154，共 154 条）", "新增六条（H-149 到 H-154，当时共 154 条）"),
])
patch("docs/product/AI-HALLUCINATION-LOG.md", [
    ("第 35 轮六条；第 15 轮只审了 PR", "第 35 轮六条，第 36 轮四条；第 15 轮只审了 PR"),
    ("本表覆盖到 2026-12-10 晚上", "本表覆盖到 2026-12-10 夜里"),
], [hall_counts])
print("placeholders left:", sum((R / f).read_text(encoding="utf-8").count("⟦") for f in ("docs/product/KNOWN-ISSUES.md",)) if WRITE else 0)
