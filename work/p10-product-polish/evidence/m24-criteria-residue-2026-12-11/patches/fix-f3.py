#!/usr/bin/env python3
"""第 37 轮返修：新加的那条测试数调用次数数错了（假探针自己不计数）。用法：python3 fix-f3.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
p = REPO / "scripts/tests/page_wait_test.py"; t = p.read_text(encoding="utf-8")
old = '''        fake.write_text('#!/usr/bin/env bash\\necho "75 830"; exit 1\\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual(rc, "rc=125", (rc, out, calls))
        self.assertGreaterEqual(int(calls.split("=")[1]), 2, "出错那一次不算有，要接着等")
'''
new = '''        # 这个假探针自己数被调了几次（写进 <脚本>.n）
        fake.write_text('#!/usr/bin/env bash\\nn=$(cat "$0.n" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$0.n"; echo "75 830"; exit 1\\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual(rc, "rc=125", (rc, out, err))
        self.assertGreaterEqual(int(Path(str(fake) + ".n").read_text()), 2, "出错那一次不算有，要接着等")
'''
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new)
if WRITE:
    p.write_text(t, encoding="utf-8")
print("ok" + (" (written)" if WRITE else " (dry-run)"))

