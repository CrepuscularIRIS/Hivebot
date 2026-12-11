#!/usr/bin/env python3
"""第 37 轮第二批测试的第五次修订（测试自己的错）：起 node 的时候多传了一个「--」，桩里取到的表达式是「--」。
用法：python3 fix-t6f.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
old = '["node", str(stub), "--", expr, label or ""]'
assert t.count(old) == 1, t.count(old)
t = t.replace(old, '["node", str(stub), expr, label or ""]')
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
