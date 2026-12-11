#!/usr/bin/env python3
"""第 37 轮第二批测试的第八次修订：把「菜单里的 Settings 最多等 3 秒」也钉住（变异检查时发现这一处没钉）。用法：python3 fix-t6i.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
old = '''        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
'''
new = '''        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
        self.assertIn("page_wait_eval 3 ", body, "菜单里的 Settings 最多等 3 秒（等不到就再点一次左下角）")
'''
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new)
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
