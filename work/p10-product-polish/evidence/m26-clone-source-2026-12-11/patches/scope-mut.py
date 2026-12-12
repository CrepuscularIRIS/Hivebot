"""第五次复核第 3 条的对照：把守卫的范围缩回 docs/product（复核者试过的改法），新加的那条必须变红。用完改回来。"""
import io, sys
p = "/tmp/bot-wt/r38/scripts/tests/product_docs_tables_test.py"
s = io.open(p, encoding="utf-8").read()
NEW = """DOCS = sorted((ROOT / "docs" / "product").glob("*.md")) + [
    ROOT / "work" / "p10-product-polish" / "PLAN.md",
    ROOT / "docs-public" / "RELEASE-NOTES.md",
]
"""
OLD = """DOCS = sorted((ROOT / "docs" / "product").glob("*.md"))
"""
if sys.argv[1] == "shrink":
    assert s.count(NEW) == 1
    io.open(p, "w", encoding="utf-8").write(s.replace(NEW, OLD))
else:
    assert s.count(OLD) == 1
    io.open(p, "w", encoding="utf-8").write(s.replace(OLD, NEW))
print("ok", sys.argv[1])
