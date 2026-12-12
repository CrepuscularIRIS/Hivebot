#!/usr/bin/env python3
import io, ast
p = '/tmp/bot-wt/r40/scripts/tests/clone_source_test.py'
s = io.open(p, encoding='utf-8').read()
o = r'''    def test_the_walk_and_the_demo_ask_before_keeping_a_failed_clone_output(self):'''
n = r'''    def test_a_directory_is_not_safe_either(self):
        # 只读审查的不阻塞第 6 条：grep 自己出错（比如传进来的是目录）时，以前那一行取反之后当成「没有不安全的地址」
        r = subprocess.run(["bash", "-c", '. "$1"; clone_stderr_safe "$2" && echo SAFE || echo UNSAFE', "t", str(CLONE_LIB), str(Path(self.tmp))],
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "UNSAFE")

    def test_the_walk_and_the_demo_ask_before_keeping_a_failed_clone_output(self):'''
assert s.count(o) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(o, n))
q = '/tmp/bot-wt/r40/scripts/tests/product_docs_tables_test.py'
t = io.open(q, encoding='utf-8').read()
o2 = r'''        # 真正查表的那一条用的必须就是这一份范围（不然上面钉住的就不是它）
        self.assertIn("problems_in_scope()", inspect.getsource(Tables.test_every_row_has_the_header_width))
'''
n2 = r'''        # 真正查表的那一条也要真的报（只读审查指出：只在源代码里找字样不够——切成空列表、加 skip 都能骗过）。
        # 直接调那一条测试：读的时候塞了坏表，它必须抛 AssertionError，话里提到这两个文件。
        with mock.patch.object(Path, "read_text", read_with_a_broken_table):
            with self.assertRaises(AssertionError) as caught:
                Tables("test_every_row_has_the_header_width").test_every_row_has_the_header_width()
        for name in ("PLAN.md", "RELEASE-NOTES.md"):
            self.assertIn(name, str(caught.exception))
'''
assert t.count(o2) == 1
t = t.replace(o2, n2)
assert t.count("import inspect") == 1
t = t.replace("import inspect" + chr(10), "")
ast.parse(t)
io.open(q, 'w', encoding='utf-8').write(t)
print('tests patched')
