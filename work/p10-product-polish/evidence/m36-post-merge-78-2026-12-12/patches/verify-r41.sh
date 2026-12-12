#!/usr/bin/env bash
# PR #79 第二个提交（只读审查 review45-1 七条不阻塞的处置）的核对：在干净检出里把六个文档退回 f095e31f 的状态，依次重放 docs-r44a.py（第一个提交的）、
# docs-r44b.py（第二个提交的；先严跑再干跑），六个文档要和提交里的逐字节相同；m36 重出一样；最后跑一遍 ext-test.py（这一笔自己的脚本和审查结论的
# 原件在 /tmp/r44-run：不在就只用树里入库的那一份，里面的脚本被改过时拦下）；最后还原。输出目录里的 verify.out 一开始清空（其余文件当遍重写）。
# 用法：verify-r41.sh <检出> <输出目录>（回测的原件和驱动在 /tmp/r43-run，必须在；/tmp/r44-run 不在也跑得通）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M36=$E/m36-post-merge-78-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
python3 $M36/patches/mk36.py . > "$O/mk36-first.out" 2>&1      # 只重出不入库：第一次干跑只要比对（m36 已经在提交里），来源清单对得上才往下
git checkout f095e31f -- $DOCS
step() { # step <脚本> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M36/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（H-241）
}
step docs-r44a 严跑 "已写 6 个文件；已改 4、新加 5、已有 0"
step docs-r44b 严跑 "已写 6 个文件；已改 17、新加 4、已有 0"
step docs-r44b 干跑 "干跑 6 个文件；已改 0、新加 0、已有 21"
if git diff --quiet HEAD -- $DOCS; then echo "六个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "六个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
echo "m36 重出（第一次，只比对）：$(tail -n 1 "$O/mk36-first.out")" | tee -a "$O/verify.out"
grep -qF "m36 重出（第一次，只比对）：这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M36/patches/mk36.py . > "$O/mk36.out" 2>&1; rc=$?
echo "m36 重出：rc=$rc；$(tail -n 1 "$O/mk36.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "m36 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
python3 $M36/patches/ext-test.py . > "$O/ext-test.out" 2>&1; rc=$?      # N1：/tmp/r44-run 不在时改读树里的，里面的脚本被改过、回测的原件不在时拦下（不动检出里的文件）
echo "树外原件的核对：rc=$rc；$(tail -n 1 "$O/ext-test.out")" | tee -a "$O/verify.out"
grep -qF "树外原件的核对：rc=0；EXT TEST: PASS" "$O/verify.out" || ok=0
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
