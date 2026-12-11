"""第 37 轮复核之后的返修，第一步的文档：验收表的 pytest 行（390 → 393）。其余文档（占位、变异数、幻觉日志、README 的复核一节）在 docs-r37g2.py。
用法：python3 docs-r37g1.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
p = REPO / "docs/product/ACCEPTANCE.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
hit = [i for i, l in enumerate(L) if l.startswith("| " + BT + "python3 -m pytest -q scripts/tests" + BT + " |")]
assert len(hit) == 1, hit
l = L[hit[0]]


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:70])
    return t.replace(old, new)


l = rep(l, "390 条全过（第 37 轮只读审查返修之后；返修之前是 385 条；",
        "393 条全过（第 37 轮复核之后的返修；只读审查返修之后是 390 条，返修之前是 385 条；")
l = rep(l, BT + "soak_wait_test.py" + BT + " 24 条", BT + "soak_wait_test.py" + BT + " 25 条")
l = rep(l, BT + "page_wait_test.py" + BT + " 18 条", BT + "page_wait_test.py" + BT + " 20 条")
L[hit[0]] = l
if WRITE:
    p.write_text("\n".join(L), encoding="utf-8")
print(p.name, "ok")
