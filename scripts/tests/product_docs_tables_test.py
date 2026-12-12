#!/usr/bin/env python3
# docs/product/*.md、work/p10-product-polish/PLAN.md、docs-public/RELEASE-NOTES.md 里每张 Markdown 表的形状：每一行的单元格数必须和表头一样，第二行必须是分隔行。
# 为什么要测：往表格里加行之后没有回读，行落错小节、少一格、多一格的情况出过好几次
# （AI-HALLUCINATION-LOG 的 H-24；第 20 轮核对时又查出 5 行）。少一格时最后一列（常常是「出处」）悄悄丢掉；
# 多一格时后面的列整体错位。读的人看不出来，只会读错。
# 第 39 轮第一次复核之后又钉两处：ACCEPTANCE §4 证据目录索引第三格里的提交短号（全是数字的不算）和版本号要在那一页自己的文件里找得到
# （第二次复核之后收紧：第三格里所有短号、所有版本号，不算 reviews/、tdd/ 两个子目录）；幻觉日志版本行的「覆盖到」不许早于
# work/LOG.md 里最晚的带日期小节（改了表却没改日期，出过两次；第二次复核之后改成取所有以日期开头的二级标题里最大的）。
# 第 40 轮（K-084）：把「PLAN 和更新说明真的被查」也钉住——读这两个文件的时候各塞一张坏表，查一遍必须报出来。
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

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


def problems_in_scope():
    return [p for doc in DOCS for p in problems(doc)]


_PAGE = {}


def page_text(folder):
    # 一个证据目录自己的文字（不分大小写；一个目录只读一次）：README.md，再按目录走其余的文本文件（.md、.txt；超过 3 MiB 的不读）；
    # 不进 reviews/、tdd/ 两个子目录——那里是复核材料和守卫自己的先红后绿，里面会引到别的提交（第二次复核的探针 I5）。
    # 有的输出文件不是干净的 UTF-8（m16 的 run/summary.txt），所以读的时候用替换而不是报错。
    key = str(folder)
    if key not in _PAGE:
        parts = []
        first = folder / "README.md"
        if first.is_file():
            parts.append(first.read_text(encoding="utf-8", errors="replace").lower())
        for root, dirs, names in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in ("reviews", "tdd")]
            for name in sorted(names):
                if not name.endswith((".md", ".txt")):
                    continue
                path = Path(root) / name
                if path == first or path.stat().st_size > 3 * 1024 * 1024:
                    continue
                parts.append(path.read_text(encoding="utf-8", errors="replace").lower())
        _PAGE[key] = "\n".join(parts)
    return _PAGE[key]


def page_has(folder, needle):
    return needle.lower() in page_text(folder)


def page_has_short(folder, needle):
    # 提交短号按前缀比。
    # 那一页里的短号要不比索引里的短、而且是它的开头：索引写 8 位而那一页只有 7 位时不算找得到（7 位核实不了第 8 位）。
    return any(len(t) >= len(needle) and t.startswith(needle)
               for t in re.findall(r"(?<![0-9a-z])[0-9a-f]{7,40}(?![0-9a-z])", page_text(folder)))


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
        found = problems_in_scope()
        self.assertEqual(found, [])


    def test_plan_and_release_notes_are_in_scope(self):
        # 第五次复核指出：把范围缩回 docs/product，其余 12 条照样全过，往 PLAN.md 里注入坏行也不报。范围本身要钉住。
        self.assertIn(ROOT / "work" / "p10-product-polish" / "PLAN.md", DOCS)
        self.assertIn(ROOT / "docs-public" / "RELEASE-NOTES.md", DOCS)

    def test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported(self):
        # K-084（第 38 轮第六次复核指出）：上面那条只钉住「在名单里」，没钉住「真的被查」——让真正查表的那条跳过这两个文件，
        # 或者读不到它们的表，其余照样全过。读这两个文件的时候各塞一张坏表（只在读取时换，不动仓库里的文件），查一遍必须报出来。
        bad = chr(10) + "| 甲 | 乙 |" + chr(10) + "|---|---|" + chr(10) + "| 只有一格 |" + chr(10)
        targets = {ROOT / "work" / "p10-product-polish" / "PLAN.md", ROOT / "docs-public" / "RELEASE-NOTES.md"}
        real = Path.read_text

        def read_with_a_broken_table(path, *args, **kwargs):
            text = real(path, *args, **kwargs)
            return text + bad if path in targets else text

        with mock.patch.object(Path, "read_text", read_with_a_broken_table):
            found = problems_in_scope()
        self.assertEqual(sorted(f.split(":")[0] for f in found), ["PLAN.md", "RELEASE-NOTES.md"], found)
        # 真正查表的那一条也要真的报（只读审查指出：只在源代码里找字样不够——切成空列表、加 skip 都能骗过）。
        # 直接调那一条测试：读的时候塞了坏表，它必须抛 AssertionError，话里提到这两个文件。
        # 它要是被 skip 了，直接调会抛 SkipTest，整条测试会被记成「跳过」而不是红——所以接住它，判不过。
        reported = None
        with mock.patch.object(Path, "read_text", read_with_a_broken_table):
            try:
                Tables("test_every_row_has_the_header_width").test_every_row_has_the_header_width()
            except AssertionError as error:
                reported = str(error)
            except unittest.SkipTest:
                self.fail("真正查表的那一条被跳过了")
        self.assertIsNotNone(reported, "真正查表的那一条没有报出这张坏表")
        for name in ("PLAN.md", "RELEASE-NOTES.md"):
            self.assertIn(name, reported)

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


    def _evidence_index_rows(self):
        path = ROOT / "docs" / "product" / "ACCEPTANCE.md"
        rows = []
        for _, table in tables(path.read_text(encoding="utf-8").splitlines()):
            if split_cells(table[0][1]) == ["目录", "对应的验收项 / 缺陷", "留证那次跑在哪个版本上"]:
                rows = [split_cells(line) for _, line in table[2:]]
        return rows

    def test_acceptance_evidence_index_rows_point_at_real_evidence(self):
        # 第 39 轮第一次复核指出：§4 证据目录索引里写错目录名、写错提交短号，守卫不拦（它的探针 G3、G4）。
        # 每一行：目录要在；第三格里所有像提交短号的串（7 到 40 位十六进制、至少带一个 a–f，不分大小写）和所有版本号（x.y.z），
        # 都要在那一页自己的文件里找得到（README.md 优先，其余是 .md、.txt；不算 reviews/、tdd/）；短号按前缀比，那一页里的不能更短。
        # 第一版只查「repo」后面第一个短号、只查开头那个版本号，第二次复核的探针 I5 到 I10、I14 都能穿过（m28 的 tdd/tdd-19.txt）。
        rows = self._evidence_index_rows()
        self.assertTrue(rows, "找不到 §4 的证据目录索引（表头：目录 | 对应的验收项 / 缺陷 | 留证那次跑在哪个版本上）")
        bad = []
        for name, _, version in rows:
            m = re.fullmatch(TICK + "([^" + TICK + "]+)" + TICK, name)
            folder = ROOT / "work" / "p10-product-polish" / "evidence" / (m.group(1) if m else name)
            if not folder.is_dir():
                bad.append(name + "：目录不在")
                continue
            for needle in sorted(set(re.findall(r"(?<![0-9a-z])([0-9a-f]{7,40})(?![0-9a-z])", version.lower()))):
                if not re.search("[a-f]", needle):
                    continue          # 全是数字的不是提交短号
                if not page_has_short(folder, needle):
                    bad.append(name + "：短号 " + needle + " 在那一页里找不到")
            for ver in sorted(set(re.findall(r"[0-9]+\.[0-9]+\.[0-9]+", version))):
                if not page_has(folder, ver):
                    bad.append(name + "：版本 " + ver + " 在那一页里找不到")
        self.assertEqual(bad, [], "ACCEPTANCE §4 的这些行在各自那一页里找不到依据")

    def test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round(self):
        # 第 39 轮第一次复核必改 2：幻觉日志版本行写「本表覆盖到 2026-12-11 上午」，可表里最后两行记的是 12-11 深夜和 12-12 的事——
        # 同一行加过两段枚举，开头的日期没跟着改。work/LOG.md 里最晚的带日期小节（任何以日期开头的二级标题；第一次复核之后
        # 的那一版只认「## 日期 第 N 轮」这一种写法，第二次复核的探针 D4 换个写法就穿过）不许晚于版本行说的「覆盖到」那一天；只比到日。
        line = [l for l in (ROOT / "docs" / "product" / "AI-HALLUCINATION-LOG.md").read_text(encoding="utf-8").splitlines()
                if l.startswith("> **版本行**")]
        rounds = re.findall(r"^## (20[0-9]{2}-[0-9]{2}-[0-9]{2})", (ROOT / "work" / "LOG.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(len(line), 1, "AI-HALLUCINATION-LOG.md 里应该恰好有一行版本行（以「> **版本行**」开头）")
        self.assertTrue(rounds, "work/LOG.md 里找不到以日期开头的二级标题（如「## 2026-12-12 第 39 轮：…」）")
        until = re.search(r"本表覆盖到 (20[0-9]{2}-[0-9]{2}-[0-9]{2})", line[0])
        self.assertTrue(until, "版本行里没找到「本表覆盖到 2026-12-12」这样的日期")
        self.assertLessEqual(max(rounds), until.group(1),
                             "work/LOG.md 里最晚的带日期小节比幻觉日志版本行说的「覆盖到」还晚：版本行的日期没跟着改")

class _fake_doc:
    # 测试自用：一个只有 name 和 read_text 的假文件。
    def __init__(self, lines):
        self.lines = lines
        self.name = "fake.md"

    def read_text(self, encoding=None):
        return chr(10).join(self.lines)


if __name__ == "__main__":
    unittest.main()