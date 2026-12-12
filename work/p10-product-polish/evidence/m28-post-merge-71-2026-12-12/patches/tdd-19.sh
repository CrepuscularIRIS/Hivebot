#!/usr/bin/env bash
# 第二次复核之后两条守卫收紧：旧守卫（4dd590b5 里的那一版）对第二次复核的探针穿过，新守卫要拦。
# 用法：tdd-19.sh <检出> <输出目录>   在带着 4dd590b5 文档、工作区干净的检出上跑（scripts/tests 里是新守卫，不要求已提交）；做完把变异还原。
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
T=scripts/tests/product_docs_tables_test.py
A=docs/product/ACCEPTANCE.md
L=work/LOG.md
for f in "$A" "$L"; do git diff --quiet -- "$f" || { echo "$f 有没提交的改动，不做"; exit 2; }; done
NEW="$O/.new_test.py"; OLD="$O/.old_test.py"
cp "$T" "$NEW"; git show 4dd590b5:"$T" > "$OLD"
restore() { cp "$NEW" "$T"; git checkout -q -- "$A" "$L"; }
trap restore EXIT   # 中途退出也把变异还原
IDX='evidence_index_rows'; DTE='not_claimed_to_stop'
both() {   # both <标签> <-k 参数>：先跑旧守卫，再跑新守卫，各记结果行和退出码
  cp "$OLD" "$T"; python3 -B -m pytest -q -p no:cacheprovider "$T" -k "$2" > "$O/.t" 2>&1; o=$?
  cp "$NEW" "$T"; python3 -B -m pytest -q -p no:cacheprovider "$T" -k "$2" > "$O/.u" 2>&1; n=$?
  echo "$1：旧守卫 $(tail -n 1 "$O/.t" | sed 's/ in .*//')（rc=$o）；新守卫 $(tail -n 1 "$O/.u" | sed 's/ in .*//')（rc=$n）"
  [ $n = 0 ] || grep -o 'AssertionError: .*' "$O/.u" | head -n 1 | cut -c1-260
  git checkout -q -- "$A" "$L"
}
mrow() {   # mrow <目录名开头> <python 片段里的新行表达式用的变量名>… 不用；见下面各个 python 段
  :
}
{
  echo "# 在 $(git rev-parse --short=8 HEAD) 的文档上；旧守卫是 4dd590b5 里的那一版，新守卫是这一次的"
  both "基线（两条都应当过）" "$IDX or $DTE"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
ls = io.open(p, encoding="utf-8").read().split("\n")
i = [k for k, l in enumerate(ls) if l.startswith("| " + chr(96) + "m28-post-merge-71")]
assert len(i) == 1 and ls[i[0]].count("repo 1f3f874c") == 1
ls[i[0]] = ls[i[0]].replace("repo 1f3f874c", "repo 6ba1f245")
io.open(p, "w", encoding="utf-8").write("\n".join(ls))
PY
  both "I5 m28 那一行的短号改成 6ba1f245（这个串只在 m28 的 reviews/、tdd/ 里出现）" "$IDX"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
ls = io.open(p, encoding="utf-8").read().split("\n")
i = [k for k, l in enumerate(ls) if l.startswith("| " + chr(96) + "m17-xvfb-reap")]
assert len(i) == 1 and ls[i[0]].count("442f136b") >= 1
ls[i[0]] = ls[i[0]].replace("442f136b", "442f136c")
io.open(p, "w", encoding="utf-8").write("\n".join(ls))
PY
  both "I6 m17 那一行「repo」后面第二个短号 442f136b 改成 442f136c" "$IDX"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
ls = io.open(p, encoding="utf-8").read().split("\n")
i = [k for k, l in enumerate(ls) if l.startswith("| " + chr(96) + "m2-ui-footprint")]
assert len(i) == 1 and ls[i[0]].count("界面判据 0.4.7") == 1
ls[i[0]] = ls[i[0]].replace("界面判据 0.4.7", "界面判据 0.4.9")
io.open(p, "w", encoding="utf-8").write("\n".join(ls))
PY
  both "I7 m2-ui-footprint 那一行不在开头的版本号 0.4.7 改成 0.4.9" "$IDX"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
s = io.open(p, encoding="utf-8").read()
assert s.count("repo 6ba1f245") == 1
io.open(p, "w", encoding="utf-8").write(s.replace("repo 6ba1f245", "提交 6ba1f246"))
PY
  both "I9 m25 那一行「repo 6ba1f245」改成「提交 6ba1f246」" "$IDX"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
ls = io.open(p, encoding="utf-8").read().split("\n")
i = [k for k, l in enumerate(ls) if l.startswith("| " + chr(96) + "m28-post-merge-71")]
assert len(i) == 1 and ls[i[0]].count("repo 1f3f874c") == 1
ls[i[0]] = ls[i[0]].replace("repo 1f3f874c", "repo 1F3F874D")
io.open(p, "w", encoding="utf-8").write("\n".join(ls))
PY
  both "I10 m28 那一行的短号改成大写的 1F3F874D" "$IDX"
  python3 - <<'PY'
import io
p = "docs/product/ACCEPTANCE.md"
ls = io.open(p, encoding="utf-8").read().split("\n")
i = [k for k, l in enumerate(ls) if l.startswith("| " + chr(96) + "m19-newcomer-walk")]
assert len(i) == 1 and ls[i[0]].count("见那一页）") == 1
ls[i[0]] = ls[i[0]].replace("见那一页）", "见那一页；d8fb3a9）")
io.open(p, "w", encoding="utf-8").write("\n".join(ls))
PY
  both "I14 m19 那一行不在「repo」后面加一个错的短号 d8fb3a9" "$IDX"
  printf '\n## 2026-12-13 · 第 40 轮：x\n' >> "$L"
  both "D4 work/LOG.md 加一个标题不带「第 N 轮」写法的更晚小节" "$DTE"
} > "$O/tdd-19.txt" 2>&1
restore; trap - EXIT
cut -c1-300 "$O/tdd-19.txt"
echo "还原之后 ACCEPTANCE.md、work/LOG.md 和 HEAD 的差别（应为 0 行）：$(git status --porcelain -- "$A" "$L" | wc -l)"
