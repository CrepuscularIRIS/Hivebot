#!/usr/bin/env bash
# 第一次复核的两条守卫：先红后绿里的红、变异。
# 红：在 8996cd52 的文档上跑新加的两条（日期那条应当红——那是一次真出过的错；索引那条基线过）。
# 变异（就是第一次复核的探针 G3、G4）：把 §4 里一个目录名改错、一个短号改错，索引那条应当红；改完还原。
# 用法：tdd-18.sh <检出> <输出目录>
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
T=scripts/tests/product_docs_tables_test.py
K='evidence_index_rows or not_claimed_to_stop'
A=docs/product/ACCEPTANCE.md
git diff --quiet -- "$A" || { echo "ACCEPTANCE.md 有没提交的改动，不做"; exit 2; }
trap 'git checkout -q -- "$A"' EXIT   # 中途退出也把变异还原
run() {   # run <说明> <pytest 的 -k 参数>：把 pytest 的输出和退出码记下来
  echo "# $1"
  python3 -B -m pytest -q -p no:cacheprovider "$T" -k "$2" > "$O/.t" 2>&1; echo "rc=$?"
  if [ "x${3:-}" = x全部 ]; then tail -n 8 "$O/.t"; else grep -n "AssertionError\|passed\|failed" "$O/.t" | cut -c1-300; fi
  rm -f "$O/.t"; echo
}
{
  echo "# 在 $(git rev-parse --short=8 HEAD) 的文档上跑新加的两条（日期那条应当红）"
  run "新加的两条" "$K" 全部
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
a = "| " + chr(96) + "m25-post-merge-regression-2026-12-11" + chr(96) + " |"
assert s.count(a) == 1
io.open(p, "w", encoding="utf-8").write(s.replace(a, a.replace("-12-11", "-12-1x")))
PY
  run "变异 G3：§4 里 m25 那一行的目录名改错（应当红）" evidence_index_rows
  git checkout -q -- "$A"
  run "还原之后（应当过）" evidence_index_rows
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
a = "0.4.7（repo 6ba1f245）"
assert s.count(a) == 1
io.open(p, "w", encoding="utf-8").write(s.replace(a, "0.4.7（repo 6ba1f246）"))
PY
  run "变异 G4：§4 里 m25 那一行的短号 6ba1f245 改成 6ba1f246（应当红）" evidence_index_rows
  git checkout -q -- "$A"
  echo "ACCEPTANCE.md 还原之后和 HEAD 的差别（应为 0 行）：$(git diff --name-only -- "$A" | wc -l)"
} > "$O/tdd-18.txt" 2>&1
grep -n "^# \|rc=\|passed\|failed\|差别" "$O/tdd-18.txt" | cut -c1-240