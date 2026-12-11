#!/usr/bin/env python3
"""第 37 轮第二批测试的第十一次修订（断言自己的错）：关设置窗那条，带角标的那一组钮是在的，该回空串；
上一版按「名字以 withIt 开头」判断，把它算成了不在。用法：python3 fix-t6l.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
OLD = """                        self.assertEqual(got[case], '""' if case.startswith("withIt") else '"closed"', (label, case, got))"""
NEW = """                        self.assertEqual(got[case], '""' if case in ("withIt", "withItText", "withBadge") else '"closed"', (label, case, got))"""
assert t.count(OLD) == 1, t.count(OLD)
t = t.replace(OLD, NEW)
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
