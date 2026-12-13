#!/usr/bin/env bash
# PR #80 第一个提交（第 45 轮第一笔：PR #79 的合并记录和合并后的回测、K-086 落成文档守卫）的核对：在干净检出里把六个文档退回 f86ad56a 的状态，重放 docs-r45a.py（先严跑再干跑），
# 六个文档要和提交里的逐字节相同；m37 重出一样；K-086 的守卫 5 passed、五个重出的页只比对还是一样（k086-regen.sh）；最后还原。输出目录里的 verify.out 一开始清空（其余文件当遍重写）。
# 用法：verify-r43.sh <检出> <输出目录>（要 /tmp/r44-run 在——PR #79 回测的原件和驱动都在它下面；k086-regen.sh 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在，它带的五份生成脚本还要 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run。
#   这一笔自己的脚本和说明的原件在 /tmp/r45-run：在就和树里入库的那一份逐字节比，不在就只用树里的）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M37=$E/m37-stage-close-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
python3 $M37/patches/mk37.py . > "$O/mk37-first.out" 2>&1      # 只重出不入库：第一次干跑只要比对（m37 已经在提交里），来源清单对得上才往下
git checkout f86ad56a -- $DOCS
step() { # step <脚本> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M37/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（H-241）
}
step docs-r45a 严跑 "已写 6 个文件；已改 10、新加 6、已有 0"
step docs-r45a 干跑 "干跑 6 个文件；已改 0、新加 0、已有 16"
if git diff --quiet HEAD -- $DOCS; then echo "六个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "六个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
echo "m37 重出（第一次，只比对）：$(tail -n 1 "$O/mk37-first.out")" | tee -a "$O/verify.out"
grep -qF "m37 重出（第一次，只比对）：这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M37/patches/mk37.py . > "$O/mk37.out" 2>&1; rc=$?
echo "m37 重出：rc=$rc；$(tail -n 1 "$O/mk37.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "m37 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py > "$O/k086-test.out" 2>&1; rc=$?
echo "K-086 的守卫：rc=$rc；$(tail -n 1 "$O/k086-test.out")" | tee -a "$O/verify.out"
grep -qF "K-086 的守卫：rc=0；5 passed" "$O/verify.out" || ok=0
bash $M37/patches/k086-regen.sh . > "$O/k086-regen.out" 2>&1; rc=$?
echo "五个重出的页、六个清单、m31 的方法：rc=$rc；$(tail -n 1 "$O/k086-regen.out")" | tee -a "$O/verify.out"
grep -qF "rc=0；REGEN RESULT: PASS" "$O/verify.out" || ok=0
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
