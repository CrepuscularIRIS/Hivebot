#!/usr/bin/env bash
# 第 46 轮（PR #82）第三个提交的入库：在 dd32784e（这一笔的第二个提交）之上跑；照 build-59.sh 改的，只换了前提里要求的提交。可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：m39 的文件是 mk39.py --write 按运行目录里的现状重出的；m38 里的四个脚本由 patch-m38b.py 改（幂等）之后重出；
#   六个文档退回 ba8a23b7、阶段报告、交接、T28b 的回执退回 0a080610，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py。
# 顺序：前提 → m39 重出两遍（定稿）、只比对 → m38 的四个脚本（第一个提交已经改过）、两份驱动的旧话，重出两遍、只比对 → 文档重放（严跑、干跑各四遍）
#   → k086-regen.sh（结果要和入库的那一份相同）→ 暂存 → 四个文档守卫 → 全部清单 → 扫暂存行 → m39 再只比对
#   → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的）。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M37=$E/m37-stage-close-2026-12-12
M38=$E/m38-stage-merge-2026-12-12
M39=$E/m39-merge-81-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r47-run; Q2=/tmp/r46-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：HEAD 是这一笔的第二个提交 dd32784e（下一行要求它）；工作树里的改动只许在证据目录、六个文档、work/ 下的四份、docs、docs-public 里
HEAD8=$(git rev-parse --short HEAD)
[ "$HEAD8" = "dd32784e" ] || { echo "这个入库脚本要在 dd32784e 上跑（PR #82 的第二个提交）；现在是 $HEAD8"; exit 1; }
ALLOWED=$(mktemp /tmp/r47-allowed3.XXXXXX)
printf '%s\n' "$E/" $DOCS work/LEARNINGS.md work/HANDOFF.md work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/tickets/receipts/T28b.md docs/ docs-public/ > "$ALLOWED"
if [ -n "$(git status --porcelain | cut -c4- | grep -v -F -f "$ALLOWED")" ]; then echo "这一笔会动的文件之外还有改动"; git status --porcelain; rm -f "$ALLOWED"; exit 1; fi
rm -f "$ALLOWED"
# 2) m39 重出两遍（定稿），再只比对
python3 $Q/mk39.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M39" | tail -n 1
python3 $Q/mk39.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M39" | tail -n 1
python3 $Q/mk39.py "$R" | tail -n 1
# 3) m38 的四个脚本（第二次确认 review46-5 的第 1、4、5 条），改完重出两遍，再只比对
python3 -B $Q/patch-m38b.py "$R"      # 前两个提交已经改过：这一步只会报「已经改过」
# 3b) 两份驱动里照抄来的旧话（只读审查 review47-1 的第 5 条；第二个提交已经改过）：m38、m39 里的和 /tmp/r46-run 的原件一起改
python3 -B $Q/patch-drv81.py "$R"
python3 $Q2/mk38.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M38" | tail -n 1
python3 $Q2/mk38.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M38" | tail -n 1
python3 $Q2/mk38.py "$R" | tail -n 1
# 4) 文档：六个文档退回 ba8a23b7、三份退回 0a080610，依次重放四个脚本
git checkout ba8a23b7 -- $DOCS
git checkout 0a080610 -- work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md
python3 $M37/patches/docs-r45b.py "$R" --write --strict-first | tail -n 1
python3 $M37/patches/docs-r45b.py "$R" | tail -n 1
python3 $M37/patches/docs-r45c.py "$R" --write --strict-first | tail -n 1
python3 $M37/patches/docs-r45c.py "$R" | tail -n 1
python3 $M38/patches/docs-r46a.py "$R" --write --strict-first | tail -n 1
python3 $M38/patches/docs-r46a.py "$R" | tail -n 1
python3 $Q/docs-r47a.py "$R" --write --strict-first > $Q/docs-r47a.out 2>&1 || { echo "docs-r47a 失败"; tail -n 8 $Q/docs-r47a.out; exit 1; }
echo "docs-r47a --write --strict-first：$(tail -n 1 $Q/docs-r47a.out)"
if [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r47a.out $Q/strict-a.txt; fi
python3 $Q/docs-r47a.py "$R" | tail -n 1
# 5) k086-regen.sh（只读）的结果要和入库的那一份相同
bash /tmp/r45-run/k086-regen.sh "$R" > $Q/regen-now.out 2>&1
tail -n 1 $Q/regen-now.out
cmp $Q/regen-now.out $M37/tdd/regen.out && echo "k086-regen.sh 的输出和入库的那一份相同"
rm -f $Q/regen-now.out
# 6) 暂存、守卫、全部清单、扫暂存行、m39 再只比对
git add -A
guards | tee $Q/guard-a.txt
grep -q '^42 passed' $Q/guard-a.txt
n=0
for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); n=$((n + 1)); (cd "$d" && sha256sum -c --quiet SHA256SUMS) || { echo "$d 的清单不过"; exit 1; }; done
echo "$n 个带清单的证据目录 sha256sum -c 都是 rc=0"
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk39.py "$R" | tail -n 1
# 7) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M39、核对脚本换成这一笔的 verify-r47.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M39\//' -e 's/verify-r43\.sh/verify-r47.sh/')"
