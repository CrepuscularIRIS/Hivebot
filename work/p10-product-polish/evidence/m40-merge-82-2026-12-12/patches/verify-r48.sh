#!/usr/bin/env bash
# 第 46 轮收尾（PR #83）的核对：在干净检出里把六个文档退回 ba8a23b7（PR #80 的第一个提交）、阶段报告、交接、T28b 的回执退回 0a080610（第二个提交），
# 依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py、docs-r48a.py（各先严跑再干跑），这九个文件要和提交里的逐字节相同；m37、m38、m39、m40 重出一样；K-086 的守卫 5 passed、k086-regen.sh；
# 带清单的证据目录都是 rc=0；这些文件里没有行首的合并冲突标记；最后还原。
# 用法：verify-r48.sh <检出> <输出目录>（m40 重出要 /tmp/r47-run 在——PR #82 合并之后那一遍和它三个提交合并之前那三遍的原件在 /tmp/r47-run，没有回退；
#   这一笔自己的脚本的原件在 /tmp/r48-run，可省：在就比，不在就只用树里的。m37 重出要 /tmp/r44-run 和 /tmp/r45-run 在——mk37.py 读的 PR #79 回测的原件和驱动在 /tmp/r44-run，没有回退；m38 重出要的目录见 m38 的「复现」一节（不要 /tmp/r46-run）；m39 重出要 /tmp/r46-run 和 /tmp/r45-run 在——PR #81 合并之后那一遍的原件和两遍合并前整遍的驱动输出在 /tmp/r46-run，
#   第二个提交那一遍的逐项原件在 /tmp/r45-run/premerge81/；k086-regen.sh 要的目录见 m37 的「复现」一节）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M37=$E/m37-stage-close-2026-12-12; M38=$E/m38-stage-merge-2026-12-12; M39=$E/m39-merge-81-2026-12-12; M40=$E/m40-merge-82-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
MGR="work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
python3 $M37/patches/mk37.py . > "$O/mk37-first.out" 2>&1; r37=$?
python3 $M38/patches/mk38.py . > "$O/mk38-first.out" 2>&1; r38=$?
python3 $M39/patches/mk39.py . > "$O/mk39-first.out" 2>&1; r39=$?
python3 $M40/patches/mk40.py . > "$O/mk40-first.out" 2>&1; r40=$?
git checkout ba8a23b7 -- $DOCS
git checkout 0a080610 -- $MGR      # 这三份是第二个提交带进来的：退回它
step() { # step <页目录> <脚本名> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$3 --strict-first"; F="$3-strict.out"; else A=""; N="$3 再干跑"; F="$3-dry.out"; fi
  python3 $1/patches/$3.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$4" "$O/line.txt" || ok=0      # 第 4 个参数才是期望的那一行
}
step $M37 严跑 docs-r45b "已写 6 个文件；已改 24、新加 3、已有 0"
step $M37 干跑 docs-r45b "干跑 6 个文件；已改 0、新加 0、已有 27"
step $M37 严跑 docs-r45c "已写 9 个文件；已改 22、新加 2、已有 0"
step $M37 干跑 docs-r45c "干跑 9 个文件；已改 0、新加 0、已有 24"
step $M38 严跑 docs-r46a "已写 7 个文件；已改 22、新加 4、已有 0"
step $M38 干跑 docs-r46a "干跑 7 个文件；已改 0、新加 0、已有 26"
step $M39 严跑 docs-r47a "已写 7 个文件；已改 17、新加 4、已有 0"
step $M39 干跑 docs-r47a "干跑 7 个文件；已改 0、新加 0、已有 21"
step $M40 严跑 docs-r48a "已写 6 个文件；已改 12、新加 4、已有 0"
step $M40 干跑 docs-r48a "干跑 6 个文件；已改 0、新加 0、已有 16"
if git diff --quiet HEAD -- $DOCS $MGR; then echo "六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "六个文档、阶段报告、交接、T28b 的回执和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
echo "m37 重出（第一次，只比对）：rc=$r37；$(tail -n 1 "$O/mk37-first.out")" | tee -a "$O/verify.out"
grep -qF "m37 重出（第一次，只比对）：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
echo "m38 重出（第一次，只比对）：rc=$r38；$(tail -n 1 "$O/mk38-first.out")" | tee -a "$O/verify.out"
grep -qF "m38 重出（第一次，只比对）：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
echo "m39 重出（第一次，只比对）：rc=$r39；$(tail -n 1 "$O/mk39-first.out")" | tee -a "$O/verify.out"
grep -qF "m39 重出（第一次，只比对）：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
echo "m40 重出（第一次，只比对）：rc=$r40；$(tail -n 1 "$O/mk40-first.out")" | tee -a "$O/verify.out"
grep -qF "m40 重出（第一次，只比对）：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
git checkout HEAD -- $DOCS $MGR
python3 $M37/patches/mk37.py . > "$O/mk37.out" 2>&1; rc=$?
echo "m37 重出：rc=$rc；$(tail -n 1 "$O/mk37.out")" | tee -a "$O/verify.out"
grep -qF "m37 重出：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M38/patches/mk38.py . > "$O/mk38.out" 2>&1; rc=$?
echo "m38 重出：rc=$rc；$(tail -n 1 "$O/mk38.out")" | tee -a "$O/verify.out"
grep -qF "m38 重出：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M39/patches/mk39.py . > "$O/mk39.out" 2>&1; rc=$?
echo "m39 重出：rc=$rc；$(tail -n 1 "$O/mk39.out")" | tee -a "$O/verify.out"
grep -qF "m39 重出：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M40/patches/mk40.py . > "$O/mk40.out" 2>&1; rc=$?
echo "m40 重出：rc=$rc；$(tail -n 1 "$O/mk40.out")" | tee -a "$O/verify.out"
grep -qF "m40 重出：rc=0；这一页和重出来的一样" "$O/verify.out" || ok=0
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py > "$O/k086-test.out" 2>&1; rc=$?
echo "K-086 的守卫：rc=$rc；$(tail -n 1 "$O/k086-test.out")" | tee -a "$O/verify.out"
grep -qF "K-086 的守卫：rc=0；5 passed" "$O/verify.out" || ok=0
bash $M37/patches/k086-regen.sh . > "$O/k086-regen.out" 2>&1; rc=$?
echo "五个重出的页、六个清单、m31 的方法：rc=$rc；$(tail -n 1 "$O/k086-regen.out")" | tee -a "$O/verify.out"
grep -qF "rc=0；REGEN RESULT: PASS" "$O/verify.out" || ok=0
n=0; bad=0
for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); n=$((n + 1)); (cd "$d" && sha256sum -c --quiet SHA256SUMS) || bad=$((bad + 1)); done
echo "带清单的证据目录：$n 个，不过的 $bad 个" | tee -a "$O/verify.out"
[ "$bad" = 0 ] && [ "$n" -ge 51 ] || ok=0
if grep -qF '作者的更正（2026-12-12，PR #80 的第二个提交）' work/p10-product-polish/STAGE-REPORT-2026-12-12.md && grep -qF '作者的更正（2026-12-12，PR #80 的第二个提交）' work/HANDOFF.md \
   && ! grep -qE '^(<<<<<<< |>>>>>>> |=======$)' $DOCS $MGR work/LEARNINGS.md; then echo "阶段报告、交接在，这些文件里没有行首的合并冲突标记" | tee -a "$O/verify.out"
else echo "阶段报告、交接或者冲突标记那一条不过" | tee -a "$O/verify.out"; ok=0; fi
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
