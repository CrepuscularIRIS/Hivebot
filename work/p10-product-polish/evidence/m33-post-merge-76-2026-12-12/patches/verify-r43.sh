#!/usr/bin/env bash
# 第 43 轮文档脚本的核对：在干净检出里把五个文档退回 80aeb909 的状态，按入库的顺序跑 docs-r43a.py（先严跑再干跑），五个文档要和提交里的逐字节相同；
# 再干跑全是「已有」；mk33 重出一样；最后还原。输出目录里的 verify.out 一开始清空（其余文件当遍重写），每一步只看当遍的退出码和当遍那一行（H-235）。
# 用法：verify-r43.sh <检出> <输出目录>（要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
git checkout 80aeb909 -- $DOCS
step() { # step <脚本名> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M33/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（H-241）
}
step docs-r43a 严跑 "已写 5 个文件；已改 8、新加 5、已有 0"
step docs-r43a 干跑 "干跑 5 个文件；已改 0、新加 0、已有 17"
if git diff --quiet HEAD -- $DOCS; then echo "五个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "五个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
python3 $M33/patches/mk33.py . > "$O/mk33.out" 2>&1; rc=$?
echo "mk33 重出：rc=$rc；$(tail -n 1 "$O/mk33.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "mk33 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
