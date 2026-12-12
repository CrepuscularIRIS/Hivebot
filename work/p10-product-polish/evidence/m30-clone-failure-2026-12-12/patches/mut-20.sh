#!/usr/bin/env bash
# K-084（第 40 轮）：新加的守卫要拦住四种改法——让真正查表的那一条只查 docs/product；让 problems() 对 PLAN 和 RELEASE-NOTES 不读表；
# 让那一条把结果切成空列表（只读审查的不阻塞第 4 条）；给那一条加 skip。四种之下这条守卫都必须红。
# 在一份拷贝里做（只拷这条测试用得到的东西），不动被测的检出；每改一次都先确认变异真的改进去了。用法：mut-20.sh <检出> <输出目录>
set -u
R="$1"; O="$2"; T="$O/tree"; rm -rf "$T"; mkdir -p "$T/scripts" "$T/docs/product" "$T/docs-public" "$T/work/p10-product-polish" "$O/home" "$O/tmp"
cp -r "$R/scripts/tests" "$T/scripts/"
cp "$R"/docs/product/*.md "$T/docs/product/"; cp "$R/docs-public/RELEASE-NOTES.md" "$T/docs-public/"; cp "$R/work/p10-product-polish/PLAN.md" "$T/work/p10-product-polish/"
F="$T/scripts/tests/product_docs_tables_test.py"
TEST="$F::Tables::test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported"
run() { (cd "$T" && HOME="$O/home" TMPDIR="$O/tmp" python3 -B -m pytest -q -p no:cacheprovider "$TEST" 2>&1 | tail -n 1); }
cp "$F" "$O/original.py"
echo "基线：$(run)"
# 变异 <编号> <说明> <改完后必须在文件里的一行>：从原样出发，用 PYTHON 改，确认那一行在，再跑
mutate() {
  local n="$1" what="$2" needle="$3"
  cp "$O/original.py" "$F"
  python3 - "$F" <<'EOF' || { echo "变异 $n：改文件的那一段失败了，停"; exit 1; }
import io, sys
p = sys.argv[1]; s = io.open(p, encoding="utf-8").read(); which = sys.argv[2] if len(sys.argv) > 2 else ""
import os
which = os.environ["MUT"]
if which == "1":
    o = "return [p for doc in DOCS for p in problems(doc)]"
    assert s.count(o) == 1
    s = s.replace(o, 'return [p for doc in DOCS if doc.parent.name == "product" for p in problems(doc)]')
elif which == "2":
    o = "    out = []" + chr(10) + '    for start, rows in tables(path.read_text(encoding="utf-8").splitlines()):'
    assert s.count(o) == 1
    s = s.replace(o, "    out = []" + chr(10) + '    if path.name in ("PLAN.md", "RELEASE-NOTES.md"):' + chr(10) + "        return out" + chr(10) + '    for start, rows in tables(path.read_text(encoding="utf-8").splitlines()):')
elif which == "3":
    o = "    def test_every_row_has_the_header_width(self):" + chr(10) + "        found = problems_in_scope()"
    assert s.count(o) == 1
    s = s.replace(o, "    def test_every_row_has_the_header_width(self):" + chr(10) + "        found = problems_in_scope()[:0]")
elif which == "4":
    o = "    def test_every_row_has_the_header_width(self):"
    assert s.count(o) == 1
    s = s.replace(o, '    @unittest.skip("变异")' + chr(10) + o)
io.open(p, "w", encoding="utf-8").write(s)
EOF
  grep -qF -- "$needle" "$F" || { echo "变异 $n 没有改进去，停"; exit 1; }
  echo "变异 $n（$what）：$(run)"
}
export MUT
MUT=1 mutate 1 "真正查表的那一条只查 docs/product" 'doc.parent.name == "product"'
MUT=2 mutate 2 "problems() 对这两个文件不读表" 'if path.name in ("PLAN.md", "RELEASE-NOTES.md"):'
MUT=3 mutate 3 "那一条把查出来的问题切成空列表" 'problems_in_scope()[:0]'
MUT=4 mutate 4 "给那一条加 skip" '@unittest.skip("变异")'
cp "$O/original.py" "$F"
echo "还原之后：$(run)"
