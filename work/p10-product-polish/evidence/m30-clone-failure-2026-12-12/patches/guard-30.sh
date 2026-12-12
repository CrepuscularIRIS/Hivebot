#!/usr/bin/env bash
# mk30.py 新加的两道自查，对着真实出过的那一次各试一遍（都要响）。只在作者的机器上跑得到（要 /tmp/r39-run）。
# 用法：guard-30.sh <检出（里面 m30 的 patches/mk30.py 是新的）> <输出目录>
set -uo pipefail
R="$1"; O="$2"; E=work/p10-product-polish/evidence/m30-clone-failure-2026-12-12
mkdir -p "$O"; cd "$R" || exit 2
git show 8420f345:"$E/patches/mk30.py" > "$O/mk30-at-8420f345.py"
python3 - "$O" > "$O/dup.txt" 2>&1 <<'PY'
import ast, io, sys
src = io.open(sys.argv[1] + "/mk30-at-8420f345.py", encoding="utf-8").read()
dups = []
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Dict):
        k = [x.value for x in node.keys if isinstance(x, ast.Constant)]
        dups += sorted(set(x for x in k if k.count(x) > 1))
assert sorted(set(dups)) == ["recheck-2.md"], dups
print("重复的键：响了", sorted(set(dups)))
PY
echo "1) 重复的键（拿第四个提交里的 mk30.py 试）：rc=$?；$(tail -n 1 "$O/dup.txt")"
X="$O/fakeroot"; rm -rf "$X"; mkdir -p "$X/$(dirname "$E")"; cp -r "$E" "$X/$E"
git show 8420f345:"$E/reviews/recheck-2.md" > "$X/$E/reviews/recheck-2.md"
python3 "$E/patches/mk30.py" "$X" > "$O/sha.txt" 2>&1; rc=$?
if grep -q '入库之后被换掉了' "$O/sha.txt" && grep -q '7f31e574fdff8b17' "$O/sha.txt" && grep -q '19b453baba09175d' "$O/sha.txt"; then
  echo "2) sha256（在拷贝里把 reviews/recheck-2.md 换成第四个提交里那份，干跑 mk30.py）：响了，rc=$rc"
else
  echo "2) sha256：没响，rc=$rc"; tail -n 3 "$O/sha.txt"
fi
rm -rf "$X"
