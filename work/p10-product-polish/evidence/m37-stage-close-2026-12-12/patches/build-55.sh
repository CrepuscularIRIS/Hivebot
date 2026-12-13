#!/usr/bin/env bash
# PR #80 第三个提交（第 45 轮第三笔：复查 review46-2 的处置）的入库：在 0a080610（第二个提交）之上跑；可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：六个文档先退回 ba8a23b7 的状态、阶段报告、交接和 T28b 的回执先退回第二个提交的状态，依次重放 docs-r45b.py（第二个提交的，改过一处文字）和 docs-r45c.py；m37 的文件是 mk37.py --write 按运行目录里的现状重出的。
# 顺序：前提 → 文档重放（r45b 严跑、干跑；r45c 严跑、干跑）→ k086-regen.sh（结果要和入库的那一份相同）→ m37 重出两遍（定稿）、只比对 → 暂存 → 四个文档守卫 → 全部清单 → 扫暂存行 → mk37 再只比对
#   → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的）。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M37=$E/m37-stage-close-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r45-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：HEAD 是 PR #80 的第二个提交；工作树里的改动只许在证据目录、六个文档、work/ 的三份交接和阶段文件、T28b 的回执、docs、docs-public 和那一条测试里
HEAD8=$(git rev-parse --short HEAD)
[ "$HEAD8" = "0a080610" ] || { echo "这个入库脚本要在 0a080610 上跑（PR #80 的第二个提交）；现在是 $HEAD8"; exit 1; }
ALLOWED=$(mktemp /tmp/r45-allowed.XXXXXX)
printf '%s\n' "$E/" $DOCS work/LEARNINGS.md work/HANDOFF.md work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/tickets/receipts/T28b.md docs/ docs-public/ scripts/tests/evidence_readme_sources_test.py > "$ALLOWED"
if [ -n "$(git status --porcelain | cut -c4- | grep -v -F -f "$ALLOWED")" ]; then echo "这一笔会动的文件之外还有改动"; git status --porcelain; rm -f "$ALLOWED"; exit 1; fi
rm -f "$ALLOWED"
# 2) 文档：退回 ba8a23b7 的状态，先重放第二个提交的脚本，再重放这一笔的
git checkout ba8a23b7 -- $DOCS
git checkout HEAD -- work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md      # 这三份是第二个提交带进来的：先退回它，这一笔再改
python3 $Q/docs-r45b.py "$R" --write --strict-first > $Q/docs-r45b.out 2>&1 || { echo "docs-r45b 失败"; tail -n 8 $Q/docs-r45b.out; exit 1; }
echo "docs-r45b --write --strict-first：$(tail -n 1 $Q/docs-r45b.out)"
python3 $Q/docs-r45b.py "$R" | tail -n 1
python3 $Q/docs-r45c.py "$R" --write --strict-first > $Q/docs-r45c.out 2>&1 || { echo "docs-r45c 失败"; tail -n 8 $Q/docs-r45c.out; exit 1; }
echo "docs-r45c --write --strict-first：$(tail -n 1 $Q/docs-r45c.out)"
if [ ! -f $Q/strict-c.txt ]; then cp $Q/docs-r45c.out $Q/strict-c.txt; fi
python3 $Q/docs-r45c.py "$R" | tail -n 1
# 3) k086-regen.sh（只读）的结果要和入库的那一份相同 → m37 重出两遍（定稿），再只比对
bash $Q/k086-regen.sh "$R" > $Q/tdd/regen-now.out 2>&1
tail -n 1 $Q/tdd/regen-now.out
cmp $Q/tdd/regen-now.out $Q/tdd/regen.out && echo "k086-regen.sh 的输出和入库的那一份相同"
rm -f $Q/tdd/regen-now.out
python3 $Q/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q/mk37.py "$R" | tail -n 1
# 4) 暂存、守卫、全部清单、扫暂存行、mk37 再只比对
git add -A
guards | tee $Q/guard-c.txt
grep -q '^42 passed' $Q/guard-c.txt
n=0
for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); n=$((n + 1)); (cd "$d" && sha256sum -c --quiet SHA256SUMS) || { echo "$d 的清单不过"; exit 1; }; done
echo "$n 个带清单的证据目录 sha256sum -c 都是 rc=0"
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk37.py "$R" | tail -n 1
# 5) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M37、核对脚本换成这一笔的 verify-r45.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M37\//' -e 's/verify-r43\.sh/verify-r45.sh/')"
