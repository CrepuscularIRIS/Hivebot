#!/usr/bin/env python3
"""第 37 轮第二批测试的第七次修订（断言自己的错）：关设置窗那条等待是反的——钮在回空串、钮不见了才回非空；
上一版对它也套了「钮在要回非空」。两种方向分开写。用法：python3 fix-t6h.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
start = t.index('''                if "'closed'" in line:   # 关：钮不见了才回非空''')
# 只换到这个测试方法为止：后面还有别的测试方法（第一版一路换到文件末尾，把后面两条测试删掉了）
ends = [x for x in (t.find("\n    def test_", start), t.find("\nif __name__", start)) if x != -1]
end = min(ends)
NEW = '''                if "'closed'" in line:   # 关：钮在的时候回空串，钮不见了才回非空
                    for case in ("withIt", "withItText", "hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""' if case.startswith("withIt") else '"closed"', (label, case, got))
                else:   # 开：钮在的时候回非空，不在回空串
                    for case in ("hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""', (label, "那个钮不在的时候要回空", case, got))
                    for case in ("withIt", "withItText"):
                        self.assertNotEqual(got[case], '""', (label, "那个钮在的时候要回非空", case, got))


'''
t = t[:start] + NEW + t[end:]
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
