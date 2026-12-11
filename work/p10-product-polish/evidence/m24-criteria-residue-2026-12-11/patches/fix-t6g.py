#!/usr/bin/env python3
"""第 37 轮第二批测试的第六次修订（桩自己的错）：「名字相近」那一组里放了「Settings」——它正是被测的名字之一。
相近的钮换成三个都不是被测名字的。用法：python3 fix-t6g.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
old = '["similar", [visible(LABEL + " x"), visible("Open settings file"), visible("Settings"), visible("Overview")]],'
assert t.count(old) == 1, t.count(old)
t = t.replace(old, '["similar", [visible(LABEL + " x"), visible("Open settings file"), visible("About DS Bot"), visible("Overview")]],')
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
