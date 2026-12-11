"""返修之后填数：work/LOG.md 的 @@R1NUMS@@ 和 m22 README 的 @@MUT@@。用法：fill-r1.py <检出> <全量那一行> <我的24项> <审查者45项> <填数时刻> [--write]"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); FULL, MINE, THEIRS = sys.argv[2], sys.argv[3], sys.argv[4]; WHEN = sys.argv[5]; WRITE = "--write" in sys.argv
M22 = "work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/README.md"
p = R / "work/LOG.md"; s = p.read_text(encoding="utf-8")
assert s.count("@@R1NUMS@@") == 1 and s.count("@@MUT@@") == 0
s = s.replace("@@R1NUMS@@", "全量 pytest " + FULL + "（返修后的树）；守卫 80 passed；`model_check_test.sh` 15 过 0 挂；两份变异在 `8135dd22` 的干净检出上重跑——入库的 24 项：" + MINE + "；审查者的 45 项：" + THEIRS + "。数填于 " + WHEN + "。")
print("ok LOG")
if WRITE: p.write_text(s, encoding="utf-8")
p = R / M22; s = p.read_text(encoding="utf-8")
assert s.count("@@MUT@@") == 1 and s.count("@@R1NUMS@@") == 0
s = s.replace("@@MUT@@", "入库的 24 项：" + MINE + "；审查者的 45 项：" + THEIRS + "；全量 pytest " + FULL + "（`reviews/pytest-after-rework.txt`）")
print("ok m22 README")
if WRITE: p.write_text(s, encoding="utf-8")
