#!/usr/bin/env python3
"""提交 Q4：ACCEPTANCE 的 pytest 行改成 450（新的 ui_footprint_goto_team_test.py 3 条）。用法：python3 acc-450.py <检出>"""
import io, sys
BT = chr(96)
p = sys.argv[1] + "/docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
old = "447 条全过（第二次复核之后补 5 条："
new = ("450 条全过（第六遍清单第 7 步不过之后补 3 条：界面核对第 3 项打开 Team 页的那一下改成按左栏那一项的坐标点、点错会再点（K-082），"
       "新的 ¤ui_footprint_goto_team_test.py¤ 3 条；第二次复核之后补 5 条：")
assert s.count(old) == 1
s = s.replace(old, new)
old = BT + "crash_probe_test.py" + BT + " 6 条、"
assert s.count(old) == 1
s = s.replace(old, old + BT + "ui_footprint_goto_team_test.py" + BT + " 3 条、")
io.open(p, "w", encoding="utf-8").write(s.replace(chr(164), BT))
print("ok")
