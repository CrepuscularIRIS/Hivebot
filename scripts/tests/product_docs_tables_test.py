#!/usr/bin/env python3
# docs/product/*.md 里每张 Markdown 表的形状：每一行的单元格数必须和表头一样，第二行必须是分隔行。
# 为什么要测：往表格里加行之后没有回读，行落错小节、少一格、多一格的情况出过好几次
# （AI-HALLUCINATION-LOG 的 H-24；第 20 轮核对时又查出 5 行）。少一格时最后一列（常常是「出处」）悄悄丢掉；
# 多一格时后面的列整体错位。读的人看不出来，只会读错。
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS = sorted((ROOT / "docs" / "product").glob("*.md"))
TICK = chr(96)


def split_cells(line):
    # 一行表格切成单元格：行内代码里的竖线、转义的竖线不算分隔符；两头可有可无的竖线不算。
    text = line.strip()
    text = re.sub(TICK + "[^" + TICK + "]*" + TICK, lambda m: m.group(0).replace("|", ""), text)
    text = text.replace(chr(92) + "|", "")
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

    def test_pipe_inside_inline_code_is_not_a_separator(self):
        self.assertEqual(len(split_cells("| " + TICK + "a|b" + TICK + " | c |")), 2)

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

class _fake_doc:
    # 测试自用：一个只有 name 和 read_text 的假文件。
    def __init__(self, lines):
        self.lines = lines
        self.name = "fake.md"

    def read_text(self, encoding=None):
        return chr(10).join(self.lines)


if __name__ == "__main__":
    unittest.main()