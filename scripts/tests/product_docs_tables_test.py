#!/usr/bin/env python3
# docs/product/*.md、work/p10-product-polish/PLAN.md、docs-public/RELEASE-NOTES.md 里每张 Markdown 表的形状：每一行的单元格数必须和表头一样，第二行必须是分隔行。
# 为什么要测：往表格里加行之后没有回读，行落错小节、少一格、多一格的情况出过好几次
# （AI-HALLUCINATION-LOG 的 H-24；第 20 轮核对时又查出 5 行）。少一格时最后一列（常常是「出处」）悄悄丢掉；
# 多一格时后面的列整体错位。读的人看不出来，只会读错。
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
# 第四次复核指出 work/p10-product-polish/PLAN.md 有一行多出一格（结尾竖线后面又接了一句），守卫没看着它；
# 从这次起 PLAN 和 RELEASE-NOTES 里的表也一起数。
DOCS = sorted((ROOT / "docs" / "product").glob("*.md")) + [
    ROOT / "work" / "p10-product-polish" / "PLAN.md",
    ROOT / "docs-public" / "RELEASE-NOTES.md",
]
TICK = chr(96)


def split_cells(line):
    # 一行表格切成单元格：只认转义的竖线（反斜杠加竖线）不算分隔符；两头可有可无的竖线不算。
    # 行内代码里没转义的竖线照算分隔符——GFM 就是这样切的（GitHub 上读的人看到的就是切错的格数）；
    # 第四次复核指出的 AI-HALLUCINATION-LOG 那一行（`^Xvfb <显示号>( |$)`）以前被这里放过了。要写竖线就转义。
    text = re.sub(re.escape(chr(92) + "|"), "", line.strip())
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in text.split("|")]


def tables(lines):
    # 产出 (起始行号, [(行号, 行)…])；围栏代码块里的行不算。
    rows, start, fenced = [], 0, False
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith(TICK * 3):
            fenced = not fenced
            continue
        if not fenced and line.startswith("|"):
            if not rows:
                start = number
            rows.append((number, line))
            continue
        if rows:
            yield start, rows
            rows = []
    if rows:
        yield start, rows


def problems(path):
    out = []
    for start, rows in tables(path.read_text(encoding="utf-8").splitlines()):
        width = len(split_cells(rows[0][1]))
        if len(rows) < 2 or not re.fullmatch("[|]([ ]*:?-+:?[ ]*[|])+", rows[1][1].strip()):
            out.append(path.name + ":" + str(start) + " 这张表缺分隔行（或分隔行写法不对）")
        for number, line in rows[1:]:
            got = len(split_cells(line))
            if got != width:
                out.append(path.name + ":" + str(number) + " 有 " + str(got) + " 格，表头是 " + str(width) + " 格")
    return out


class SplitCells(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(split_cells("| a | b |"), ["a", "b"])

    def test_no_trailing_pipe_counts_the_same(self):
        self.assertEqual(len(split_cells("| a | b")), 2)

    def test_empty_cell(self):
        self.assertEqual(split_cells("| a | | c |"), ["a", "", "c"])

    def test_an_unescaped_pipe_inside_inline_code_is_a_separator(self):
        # 第四次复核指出：GFM（GitHub 的读法）切格时不看反引号——行内代码里没转义的竖线照样把这一格切成两格。
        # 以前的测试把「不算分隔符」钉成了对的，所以 AI-HALLUCINATION-LOG 里 `a( |$)` 那一行读的人看到的是 5 格，守卫说没事。
        self.assertEqual(split_cells("| " + TICK + "a|b" + TICK + " | c |"), [TICK + "a", "b" + TICK, "c"])

    def test_an_escaped_pipe_inside_inline_code_is_not_a_separator(self):
        self.assertEqual(len(split_cells("| " + TICK + "a" + chr(92) + "|b" + TICK + " | c |")), 2)

    def test_escaped_pipe_is_not_a_separator(self):
        self.assertEqual(len(split_cells("| a " + chr(92) + "| b | c |")), 2)


class Tables(unittest.TestCase):
    def test_fenced_code_is_ignored(self):
        text = ["| a | b |", "|---|---|", "| 1 | 2 |", TICK * 3 + "sh", "| x |", TICK * 3, "not | a | table"]
        found = list(tables(text))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][0], 1)
        self.assertEqual(len(found[0][1]), 3)

    def test_table_without_separator_row_is_reported(self):
        path = _fake_doc(["| a | b |", "| 1 | 2 |"])
        self.assertEqual(problems(path), ["fake.md:1 这张表缺分隔行（或分隔行写法不对）"])

    def test_docs_dir_is_not_empty(self):
        self.assertTrue(DOCS)

    def test_every_row_has_the_header_width(self):
        found = [p for doc in DOCS for p in problems(doc)]
        self.assertEqual(found, [])


    def test_plan_and_release_notes_are_in_scope(self):
        # 第五次复核指出：把范围缩回 docs/product，其余 12 条照样全过，往 PLAN.md 里注入坏行也不报。范围本身要钉住。
        self.assertIn(ROOT / "work" / "p10-product-polish" / "PLAN.md", DOCS)
        self.assertIn(ROOT / "docs-public" / "RELEASE-NOTES.md", DOCS)

    def test_hallucination_log_category_counts_match_rows(self):
        # 第 23 轮加：往主表加了七行、分类计数表却把「工具误用」多写了一条（H-53）。
        # 分类计数表写的条数必须等于主表里各类的实际行数。
        path = ROOT / "docs" / "product" / "AI-HALLUCINATION-LOG.md"
        written, actual = None, {}
        for _, rows in tables(path.read_text(encoding="utf-8").splitlines()):
            head = split_cells(rows[0][1])
            if head == ["类别", "含义", "本表条数"]:
                written = {split_cells(line)[0]: int(split_cells(line)[2]) for _, line in rows[2:]}
            elif head[:3] == ["编号", "何时", "类别"]:
                for _, line in rows[2:]:
                    kind = split_cells(line)[2]
                    actual[kind] = actual.get(kind, 0) + 1
        self.assertIsNotNone(written, "找不到分类计数表（表头：类别 | 含义 | 本表条数）")
        self.assertTrue(actual, "找不到逐条记录的主表（表头以 编号 | 何时 | 类别 开头）")
        self.assertEqual(written, actual, "分类计数表和主表里各类的实际行数对不上")
    def test_the_pytest_line_in_acceptance_matches_what_is_collected(self):
        # 第二次验收复验发现：这一行还写着 wait_window_test.py 50 条（实际是 54 条）——第三轮小修把测试加到 54 条，
        # 改了同一个文件里的另一处，漏了这一行。行里写的总数和逐文件的条数，必须和现在收集到的一致。
        path = ROOT / "docs" / "product" / "ACCEPTANCE.md"
        lines = [line for line in path.read_text(encoding="utf-8").splitlines()
                 if TICK + "python3 -m pytest -q scripts/tests" + TICK in line]
        self.assertEqual(len(lines), 1, "ACCEPTANCE.md 里讲 pytest scripts/tests 的应该恰好一行")
        total = re.search("([0-9]+) 条全过", lines[0])
        listed = re.findall(TICK + "([a-z0-9_]+_test[.]py)" + TICK + " ([0-9]+) 条", lines[0])
        self.assertTrue(total and listed, "这一行里没找到「N 条全过」或逐文件的「x_test.py N 条」")
        out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "scripts/tests"],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
        actual = {}
        for row in out.splitlines():
            if "::" in row:
                name = row.split("::")[0].rsplit("/", 1)[-1]
                actual[name] = actual.get(name, 0) + 1
        wrong = {name: (int(n), actual.get(name, 0)) for name, n in listed if actual.get(name) != int(n)}
        self.assertEqual(wrong, {}, "ACCEPTANCE.md 的 pytest 行里，这些文件的条数和实际收集到的对不上（写着的, 实际）")
        self.assertEqual(sum(actual.values()), int(total.group(1)), "ACCEPTANCE.md 的 pytest 行：总数和实际收集到的对不上")


class _fake_doc:
    # 测试自用：一个只有 name 和 read_text 的假文件。
    def __init__(self, lines):
        self.lines = lines
        self.name = "fake.md"

    def read_text(self, encoding=None):
        return chr(10).join(self.lines)


if __name__ == "__main__":
    unittest.main()