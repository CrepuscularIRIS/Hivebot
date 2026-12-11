#!/usr/bin/env python3
"""第 37 轮第二批测试的第四次修订（还是测试自己的错）：R3 等下拉选项的那一行也是以 page_wait_eval 开头的，
挑「开、关设置窗的三条等待」时要把它排除。用法：python3 fix-t6e.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
A = 'waits = [l for l in text.split("\\n") if l.strip().startswith("page_wait_eval ")]\n'
B = 'waits = [l.strip() for l in text.split("\\n") if l.strip().startswith("page_wait_eval ")]   # R3 那两行在 XYR=、XYB= 里，不算\n'
assert t.count(A) == 1 and t.count(B) == 1, (t.count(A), t.count(B))
t = t.replace(A, 'waits = [l for l in text.split("\\n") if l.strip().startswith("page_wait_eval ") and "role=option" not in l]   # 不算 R3 等下拉选项的那一行\n')
t = t.replace(B, 'waits = [l.strip() for l in text.split("\\n") if l.strip().startswith("page_wait_eval ") and "role=option" not in l]   # 不算 R3 等下拉选项的那一行\n')
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
