#!/usr/bin/env python3
"""第 37 轮：ACCEPTANCE.md 的 pytest 行改成 372 条和新的逐文件条数。用法：python3 fix-a1.py [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "docs/product/ACCEPTANCE.md"
t = p.read_text(encoding="utf-8")
REPL = [
    ("356 条全过（第 36 轮；第 35 轮是 335 条；", "372 条全过（第 37 轮；第 36 轮是 356 条；第 35 轮是 335 条；"),
    ("¤verdict_rerun_findings_test.py¤ 4 条", "¤verdict_rerun_findings_test.py¤ 5 条"),
    ("¤soak_wait_test.py¤ 14 条", "¤soak_wait_test.py¤ 22 条"),
    ("¤mp_group_title_test.py¤ 6 条；", "¤mp_group_title_test.py¤ 7 条、¤main_path_evidence_test.py¤ 22 条、¤page_wait_test.py¤ 5 条；"),
]
BT = chr(96)
for old, new in REPL:
    old, new = old.replace("¤", BT), new.replace("¤", BT)
    n = t.count(old)
    assert n == 1, (n, old)
    t = t.replace(old, new)
line = [l for l in t.split("\n") if "python3 -m pytest -q scripts/tests" in l]
assert len(line) == 1
print(len(line[0]), line[0][:60], "…")
print(" ".join(line[0].split("其中")[1:])[:700])
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
