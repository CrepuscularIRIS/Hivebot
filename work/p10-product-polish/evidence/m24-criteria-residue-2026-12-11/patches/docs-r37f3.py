#!/usr/bin/env python3
"""第 37 轮返修的文档补丁 f3：带着文档的提交 87661a7b 上的全量输出。用法：python3 docs-r37f3.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
EV = REPO / "work/p10-product-polish/evidence"
BT = chr(96)
out = {}


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:50])
    return t.replace(old, new)


t = (Path("/tmp/r37-run/pytest-g.txt").read_text(encoding="utf-8"))
assert "390 passed, 4 subtests passed in 211.21s" in t and "pytest rc=0" in t
t = Path("/tmp/r37-run/model-check-g.out").read_text(encoding="utf-8")
assert "pass=15 fail=0" in t and "model_check rc=0" in t

p = EV / "m24-criteria-residue-2026-12-11/README.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "再下一个提交改 | " + BT + "mutations/on-3a851ca0-pytest-f.txt" + BT + " |\n",
        "再下一个提交改 | " + BT + "mutations/on-3a851ca0-pytest-f.txt" + BT + " |\n"
        "| " + BT + "87661a7b" + BT + "（带着文档和证据） | **390 passed, 4 subtests passed in 211.21s**；" + BT + "model_check_test.sh" + BT + " pass=15 fail=0 | " + BT + "mutations/on-87661a7b-pytest-g.txt" + BT + "、" + BT + "on-87661a7b-model-check-g.txt" + BT + " |\n")
t = rep(t, "- 返修提交 " + BT + "3a851ca0" + BT + " 单独拿出来全量有 2 条红（见「测试」）；带着文档的下一个提交才全绿，它的输出见 " + BT + "mutations/" + BT + " 里以它自己的提交号命名的那一份（如果有）。\n",
        "- 返修提交 " + BT + "3a851ca0" + BT + " 单独拿出来全量有 2 条红（见「测试」）；带着文档和证据的下一个提交 " + BT + "87661a7b" + BT + " 上全绿（见「测试」的表）。再下一个提交只加了这份输出和几句话，提交之前跑了三个文档守卫（32 passed），没有再跑全量。\n")
out[p] = t

p = REPO / "work/LOG.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "全量 pytest 2 failed, 388 passed in 212.03s（就是上面那两条）。",
        "全量 pytest 2 failed, 388 passed in 212.03s（就是上面那两条）；带着文档和证据的提交 " + BT + "87661a7b" + BT + " 上 390 passed, 4 subtests passed in 211.21s，" + BT + "model_check_test.sh" + BT + " pass=15 fail=0（" + BT + "m24…/mutations/on-87661a7b-*" + BT + "）。")
out[p] = t

p = REPO / "docs-public/RELEASE-NOTES.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("   - 修后重跑（作者）：入库清单第 07 步单独重跑 3 遍，全 OK；20 单元 20/20，")]
assert len(i) == 1
L[i[0]] = L[i[0]].replace("全 OK；20 单元 20/20，", "全 OK；20 单元 20/20，", 1).replace("秒。演示 3 遍没有再跑", "秒；全量 390 条全过（" + BT + "87661a7b" + BT + "）。演示 3 遍没有再跑", 1)
assert "全量 390 条全过" in L[i[0]]
out[p] = "\n".join(L)

for p, t in out.items():
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(p.name, "ok")
