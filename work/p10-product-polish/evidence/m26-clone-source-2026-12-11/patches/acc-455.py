#!/usr/bin/env python3
"""提交 T：ACCEPTANCE 的 pytest 行改成 455（ui_footprint_goto_team_test.py 3 → 8 条）。用法：python3 acc-455.py <检出>"""
import io, sys
BT = chr(96)
p = sys.argv[1] + "/docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
Q = BT + "ui_footprint_goto_team_test.py" + BT
pairs = [
    ("450 条全过（第六遍清单第 7 步不过之后补 3 条：", "455 条全过（第六遍清单第 7 步不过之后补 8 条："),
    ("新的 " + Q + " 3 条；", "新的 " + Q + " 8 条（第三次复核之后多 5 条：成功的条件、点的坐标、每轮等的次数都钉住，同名的钮取最后一个）；"),
    (Q + " 3 条、", Q + " 8 条、"),
]
for old, new in pairs:
    assert s.count(old) == 1, (s.count(old), old[:40])
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
