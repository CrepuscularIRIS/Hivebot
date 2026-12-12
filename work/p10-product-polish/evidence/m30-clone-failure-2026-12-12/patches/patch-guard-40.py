#!/usr/bin/env python3
import io, ast
p = '/tmp/bot-wt/r40/scripts/tests/product_docs_tables_test.py'
s = io.open(p, encoding='utf-8').read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (s.count(o), o[:60])
    s = s.replace(o, n)
rep(r'''# work/LOG.md 里最晚的带日期小节（改了表却没改日期，出过两次；第二次复核之后改成取所有以日期开头的二级标题里最大的）。
''', r'''# work/LOG.md 里最晚的带日期小节（改了表却没改日期，出过两次；第二次复核之后改成取所有以日期开头的二级标题里最大的）。
# 第 40 轮（K-084）：把「PLAN 和更新说明真的被查」也钉住——读这两个文件的时候各塞一张坏表，查一遍必须报出来。
''')
rep(r'''import os
import re
''', r'''import inspect
import os
import re
''')
rep(r'''import unittest
from pathlib import Path
''', r'''import unittest
from pathlib import Path
from unittest import mock
''')
rep(r'''            out.append(path.name + ":" + str(number) + " 有 " + str(got) + " 格，表头是 " + str(width) + " 格")
    return out
''', r'''            out.append(path.name + ":" + str(number) + " 有 " + str(got) + " 格，表头是 " + str(width) + " 格")
    return out


def problems_in_scope():
    return [p for doc in DOCS for p in problems(doc)]
''')
rep(r'''        found = [p for doc in DOCS for p in problems(doc)]
        self.assertEqual(found, [])
''', r'''        found = problems_in_scope()
        self.assertEqual(found, [])
''')
rep(r'''        self.assertIn(ROOT / "docs-public" / "RELEASE-NOTES.md", DOCS)
''', r'''        self.assertIn(ROOT / "docs-public" / "RELEASE-NOTES.md", DOCS)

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
        # 真正查表的那一条用的必须就是这一份范围（不然上面钉住的就不是它）
        self.assertIn("problems_in_scope()", inspect.getsource(Tables.test_every_row_has_the_header_width))
''')
ast.parse(s)
io.open(p, 'w', encoding='utf-8').write(s)
print('guards patched')
