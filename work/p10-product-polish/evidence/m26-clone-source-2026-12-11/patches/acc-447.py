#!/usr/bin/env python3
"""提交 Q：ACCEPTANCE 的 pytest 行改成 447（fresh_boot_evidence_test 77、crash_probe_test 6）。用法：python3 acc-447.py <检出>"""
import io, sys
BT = chr(96)
p = sys.argv[1] + "/docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
old = "442 条全过（只读复核之后、第 4 遍清单第 5 步不过之后补 11 条："
new = ("447 条全过（第二次复核之后补 5 条：钉住 K-081 那三处改动的时间常数，出错时的说明要说清原因——"
       "¤fresh_boot_evidence_test.py¤ 多 3 条、¤crash_probe_test.py¤ 多 2 条；只读复核之后、第 4 遍清单第 5 步不过之后补 11 条：")
assert s.count(old) == 1
s = s.replace(old, new)
old = BT + "fresh_boot_evidence_test.py" + BT + " 74 条、" + BT + "crash_probe_test.py" + BT + " 4 条、"
assert s.count(old) == 1
s = s.replace(old, BT + "fresh_boot_evidence_test.py" + BT + " 77 条、" + BT + "crash_probe_test.py" + BT + " 6 条、")
io.open(p, "w", encoding="utf-8").write(s.replace(chr(164), BT))
print("ok")
