#!/usr/bin/env python3
"""第 37 轮第二批测试的第九次修订：真界面上读到左栏那一项的文字是「Team」加换行加角标「2」——等左栏的那条等待
只认整个文字就是 Team 的，等了 15 秒也没等到（入库清单和调试那两遍都打了「注意」）。加一组带角标的样例。
用法：python3 fix-t6j.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
BS = chr(92)


def sub(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


# 桩里加一组：文字是「名字 + 换行 + 角标」
sub('''                  ["withItText", [visible(LABEL), visible("Overview")]],
''', '''                  ["withItText", [visible(LABEL), visible("Overview")]],
                  ["withBadge", [visible(LABEL + "\\n2"), visible("Overview")]],
''')
# 断言：带角标的也算在（真界面上 Team 那一项的文字是「Team\\n2」，2026-12-11 读到的）
sub('''                if "'closed'" in line:   # 关：钮在的时候回空串，钮不见了才回非空
                    for case in ("withIt", "withItText", "hiddenOnly", "similar", "none"):
''', '''                if "'closed'" in line:   # 关：钮在的时候回空串，钮不见了才回非空
                    for case in ("withIt", "withItText", "withBadge", "hiddenOnly", "similar", "none"):
''')
sub('''                else:   # 开：钮在的时候回非空，不在回空串
                    for case in ("hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""', (label, "那个钮不在的时候要回空", case, got))
                    for case in ("withIt", "withItText"):
''', '''                else:   # 开：钮在的时候回非空，不在回空串
                    for case in ("hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""', (label, "那个钮不在的时候要回空", case, got))
                    for case in ("withIt", "withItText", "withBadge"):
''')
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
