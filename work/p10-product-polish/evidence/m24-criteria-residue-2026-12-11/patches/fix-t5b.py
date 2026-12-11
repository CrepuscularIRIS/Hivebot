#!/usr/bin/env python3
"""第 37 轮 K-073 的后半（R3）测试的小修：err 那一行可能有很多行（探针每错一次写一行），压成一行再比；
「表达式作为一个参数」那条忘了设 PW_LIB。用法：python3 fix-t5b.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
BS = chr(92)


def sub(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70])
    t = t.replace(old, new)


sub('echo "err=[$(cat "$PW_ERR")]"', 'echo "err=[$(tr "' + BS + BS + 'n" "|" < "$PW_ERR" | cut -c1-160)]"')
sub('        cmd = subprocess.run(["bash", "-c", body, "t", str(fake)], capture_output=True, text=True, timeout=60)',
    '        cmd = subprocess.run(["bash", "-c", body, "t", str(fake)], capture_output=True, text=True, env=dict(os.environ, PW_LIB=str(LIB)), timeout=60)')
sub('''        self.assertEqual((rc, out), ("rc=127", "out=[]"))
''', '''        self.assertEqual((rc, out), ("rc=127", "out=[]"))
        self.assertIn("No such file or directory", err, "探针的 stderr 要原样交给判据（判据据此写「页面出错」的原因）")
''')
sub("""        self.assertIn('[role=option]', body, "等的是下拉的选项已经画出来")
""", """        self.assertIn('[role=option]', body, "等的是下拉的选项已经画出来")
        self.assertIn("return o.length ? 'open' : ''", body, "选项没画出来就不能说画好了")
""")

print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
