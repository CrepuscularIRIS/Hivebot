#!/usr/bin/env bash
# PR #80 第三个提交（第 45 轮第三笔：复查 review46-2 的处置）的核对：在干净检出里把六个文档退回 ba8a23b7（第一个提交）的状态，先重放 docs-r45b.py 再重放 docs-r45c.py
# （各先严跑再干跑），六个文档要和提交里的逐字节相同；m37 重出一样；经理的两份文件、T28b 的回执、LEARNINGS.md 的几句话在；K-086 的守卫 5 passed、k086-regen.sh；
# 带清单的证据目录都是 rc=0；最后还原。
# 用法：verify-r45.sh <检出> <输出目录>（m37 重出要 /tmp/r44-run 在；k086-regen.sh 要的目录见这一页「复现」一节。这一笔自己的脚本的原件在 /tmp/r45-run：在就比，不在就只用树里的）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M37=$E/m37-stage-close-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
python3 $M37/patches/mk37.py . > "$O/mk37-first.out" 2>&1
git checkout ba8a23b7 -- $DOCS
git checkout 0a080610 -- work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md      # 这三份退回第二个提交的状态
step() { # step <脚本> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M37/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（H-241）
}
step docs-r45b 严跑 "已写 6 个文件；已改 24、新加 3、已有 0"
step docs-r45b 干跑 "干跑 6 个文件；已改 0、新加 0、已有 27"
step docs-r45c 严跑 "已写 9 个文件；已改 22、新加 2、已有 0"
step docs-r45c 干跑 "干跑 9 个文件；已改 0、新加 0、已有 24"
if git diff --quiet HEAD -- $DOCS work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md; then echo "六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "六个文档、阶段报告、交接、T28b 的回执和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
echo "m37 重出（第一次，只比对）：$(tail -n 1 "$O/mk37-first.out")" | tee -a "$O/verify.out"
grep -qF "m37 重出（第一次，只比对）：这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M37/patches/mk37.py . > "$O/mk37.out" 2>&1; rc=$?
echo "m37 重出：rc=$rc；$(tail -n 1 "$O/mk37.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "m37 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py > "$O/k086-test.out" 2>&1; rc=$?
echo "K-086 的守卫：rc=$rc；$(tail -n 1 "$O/k086-test.out")" | tee -a "$O/verify.out"
grep -qF "K-086 的守卫：rc=0；5 passed" "$O/verify.out" || ok=0
bash $M37/patches/k086-regen.sh . > "$O/k086-regen.out" 2>&1; rc=$?
echo "五个重出的页、六个清单、m31 的方法：rc=$rc；$(tail -n 1 "$O/k086-regen.out")" | tee -a "$O/verify.out"
grep -qF "rc=0；REGEN RESULT: PASS" "$O/verify.out" || ok=0
n=0; bad=0
for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); n=$((n + 1)); (cd "$d" && sha256sum -c --quiet SHA256SUMS) || bad=$((bad + 1)); done
echo "带清单的证据目录：$n 个，不过的 $bad 个" | tee -a "$O/verify.out"
[ "$bad" = 0 ] && [ "$n" -ge 48 ] || ok=0
if grep -qF '作者的更正（2026-12-12，PR #80 的第二个提交）' work/p10-product-polish/STAGE-REPORT-2026-12-12.md && grep -qF '作者的更正（2026-12-12，PR #80 的第二个提交）' work/HANDOFF.md \
   && ! grep -qE '^(<<<<<<< |>>>>>>> |=======$)' $DOCS work/LEARNINGS.md work/HANDOFF.md work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/tickets/receipts/T28b.md; then echo "阶段报告、交接在，这些文件里没有行首的合并冲突标记" | tee -a "$O/verify.out"
else echo "阶段报告、交接或者冲突标记那一条不过" | tee -a "$O/verify.out"; ok=0; fi
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
