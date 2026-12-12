#!/usr/bin/env bash
# K-084（第 40 轮）：新加的守卫要拦住两种改法——让真正查表的那一条只查 docs/product；让 problems() 对 PLAN 和 RELEASE-NOTES 不读表。
# 在一份拷贝里做（只拷这条测试用得到的东西），不动被测的检出。用法：mut-20.sh <检出> <输出目录>
set -u
R="$1"; O="$2"; T="$O/tree"; rm -rf "$T"; mkdir -p "$T/scripts" "$T/docs/product" "$T/docs-public" "$T/work/p10-product-polish" "$O/home" "$O/tmp"
cp -r "$R/scripts/tests" "$T/scripts/"
cp "$R"/docs/product/*.md "$T/docs/product/"; cp "$R/docs-public/RELEASE-NOTES.md" "$T/docs-public/"; cp "$R/work/p10-product-polish/PLAN.md" "$T/work/p10-product-polish/"
F="$T/scripts/tests/product_docs_tables_test.py"
run() { (cd "$T" && HOME="$O/home" TMPDIR="$O/tmp" python3 -B -m pytest -q -p no:cacheprovider "$F::Tables::test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported" 2>&1 | tail -n 1); }
cp "$F" "$O/original.py"
echo "基线：$(run)"
python3 - "$F" m1 <<'EOF' || { echo "改文件的那一段失败了，停"; exit 1; }
import io, sys
p = sys.argv[1]; s = io.open(p, encoding='utf-8').read()
o = 'return [p for doc in DOCS for p in problems(doc)]'
assert s.count(o) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(o, 'return [p for doc in DOCS if doc.parent.name == "product" for p in problems(doc)]'))
EOF
grep -q 'doc.parent.name == "product"' "$F" || { echo "变异 1 没有改进去，停"; exit 1; }
echo "变异 1（真正查表的那一条只查 docs/product）：$(run)"
cp "$O/original.py" "$F"
python3 - "$F" m2 <<'EOF' || { echo "改文件的那一段失败了，停"; exit 1; }
import io, sys
p = sys.argv[1]; s = io.open(p, encoding='utf-8').read()
o = '    out = []' + chr(10) + '    for start, rows in tables(path.read_text(encoding="utf-8").splitlines()):'
assert s.count(o) == 1
io.open(p, 'w', encoding='utf-8').write(s.replace(o, '    out = []' + chr(10) + '    if path.name in ("PLAN.md", "RELEASE-NOTES.md"):' + chr(10) + '        return out' + chr(10) + '    for start, rows in tables(path.read_text(encoding="utf-8").splitlines()):'))
EOF
grep -q 'if path.name in ("PLAN.md", "RELEASE-NOTES.md"):' "$F" || { echo "变异 2 没有改进去，停"; exit 1; }
echo "变异 2（problems() 对这两个文件不读表）：$(run)"
cp "$O/original.py" "$F"
echo "还原之后：$(run)"
