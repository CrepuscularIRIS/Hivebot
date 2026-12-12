#!/usr/bin/env python3
"""提交 Q3：钉住轮询间隔的那条断言改成连着换行符一起比（改之前「3000」是「30000」的子串，复核者的 M15 照样存活）。
用法：python3 fix-pin-r38g.py <分支工作树>"""
import sys
from pathlib import Path
p = Path(sys.argv[1]).resolve() / "scripts/tests/crash_probe_test.py"
s = p.read_text(encoding="utf-8")
old = '        self.assertIn("const NEWPART_POLL_MS = 3000", text)\n'
new = ('        self.assertIn("const NEWPART_POLL_MS = 3000\\n", text)      # 连着换行符一起比：「3000」是「30000」的子串，只比子串钉不住\n')
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
