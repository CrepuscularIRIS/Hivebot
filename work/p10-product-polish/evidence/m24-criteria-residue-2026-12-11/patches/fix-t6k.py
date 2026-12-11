#!/usr/bin/env python3
"""第 37 轮第二批测试的第十次修订（桩自己的错）：带角标那一组在测试文件里写成了「反斜杠 n 2」，
测试运行时那段桩是放在普通三引号字符串里的，反斜杠 n 被解成了真换行，node 一编译就报错。要写成两个反斜杠。
用法：python3 fix-t6k.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
OLD = r'''["withBadge", [visible(LABEL + "\n2"), visible("Overview")]],'''
NEW = r'''["withBadge", [visible(LABEL + "\\n2"), visible("Overview")]],'''
assert t.count(OLD) == 1, t.count(OLD)
t = t.replace(OLD, NEW)
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
