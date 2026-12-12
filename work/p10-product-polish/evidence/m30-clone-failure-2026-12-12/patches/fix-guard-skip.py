#!/usr/bin/env python3
import io, ast
q = '/tmp/bot-wt/r40/scripts/tests/product_docs_tables_test.py'
t = io.open(q, encoding='utf-8').read()
o = r'''        with mock.patch.object(Path, "read_text", read_with_a_broken_table):
            with self.assertRaises(AssertionError) as caught:
                Tables("test_every_row_has_the_header_width").test_every_row_has_the_header_width()
        for name in ("PLAN.md", "RELEASE-NOTES.md"):
            self.assertIn(name, str(caught.exception))
'''
n = r'''        # 它要是被 skip 了，直接调会抛 SkipTest，整条测试会被记成「跳过」而不是红——所以接住它，判不过。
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
'''
assert t.count(o) == 1
t = t.replace(o, n)
ast.parse(t)
io.open(q, 'w', encoding='utf-8').write(t)
print('guard fixed')
