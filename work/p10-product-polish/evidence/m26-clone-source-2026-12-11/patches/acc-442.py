#!/usr/bin/env python3
"""提交 N：ACCEPTANCE 的 pytest 行改成 442（fresh_boot_evidence_test 74、crash_probe_test 4）。用法：python3 acc-442.py <检出>"""
import io, sys
p = sys.argv[1] + "/docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
old = "431 条全过（第 38 轮返修之后重跑清单，开场判据 A3 的一处假 FAIL 修掉、补 3 条；"
new = ("442 条全过（只读复核之后、第 4 遍清单第 5 步不过之后补 11 条：fresh-boot 判据停引擎之前等 worker 接的第一件委派做完（K-081），"
       "¤fresh_boot_evidence_test.py¤ 多 7 条、新的 ¤crash_probe_test.py¤ 4 条；第 38 轮返修之后重跑清单，开场判据 A3 的一处假 FAIL 修掉、补 3 条；")
assert s.count(old) == 1
s = s.replace(old, new)
old = chr(96) + "clone_source_test.py" + chr(96) + " 29 条、"
assert s.count(old) == 1
s = s.replace(old, old + "¤fresh_boot_evidence_test.py¤ 74 条、¤crash_probe_test.py¤ 4 条、")
io.open(p, "w", encoding="utf-8").write(s.replace(chr(164), chr(96)))
print("ok")
