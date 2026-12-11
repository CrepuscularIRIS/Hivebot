#!/usr/bin/env python3
"""第 37 轮第二批测试的第三次修订（两处是测试自己的错，实现没动）：
  1. 挑「开、关设置窗那三条等待」的时候，原样找子串会把 R3 的两行（XYR、XYB）也算进来：改成只认以 page_wait_eval 开头的行；
  2. R1 那段 case 的行为测试，把抽出来的那段 echo 了出来、没有执行。
用法：python3 fix-t6d.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


sub('waits = [l for l in text.split("\\n") if "page_wait_eval" in l and "$P " in l]\n',
    'waits = [l for l in text.split("\\n") if l.strip().startswith("page_wait_eval ")]\n')
sub('waits = [l.strip() for l in text.split("\\n") if "page_wait_eval" in l and "$P " in l and "role=option" not in l]\n',
    'waits = [l.strip() for l in text.split("\\n") if l.strip().startswith("page_wait_eval ")]   # R3 那两行在 XYR=、XYB= 里，不算\n')
sub('''            cmd = subprocess.run(["bash", "-c", 'FAIL=0; R1="$1"; echo "$2"; echo "FAIL=$FAIL"', "t", r1, block],
''', '''            cmd = subprocess.run(["bash", "-c", 'FAIL=0; R1="$1"; ' + block + '; echo "FAIL=$FAIL"', "t", r1],
''')
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
