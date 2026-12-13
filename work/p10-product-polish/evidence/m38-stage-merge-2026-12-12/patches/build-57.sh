#!/usr/bin/env bash
# PR #81 第二个提交（第四次核对 review46-4 十条不阻塞的处置）的入库：在 e1f4c624（这一笔的第一个提交）之上跑；照 build-56.sh 改的，只换了前提里要求的提交。可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：m38 的文件是 mk38.py --write 按运行目录里的现状重出的；m37 的生成脚本由 patch-mk37g.py 改（幂等）之后重出；六个文档退回 ba8a23b7、
#   阶段报告、交接、T28b 的回执退回 0a080610，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py。
# 顺序：前提 → m38 重出两遍（定稿）、只比对 → m37 的 3c 节那一句改掉、重出两遍、只比对 → 文档重放（严跑、干跑各三遍）→ k086-regen.sh（结果要和入库的那一份相同）
#   → 暂存 → 四个文档守卫 → 全部清单 → 扫暂存行 → m38 再只比对 → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的）。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M37=$E/m37-stage-close-2026-12-12
M38=$E/m38-stage-merge-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r46-run; Q0=/tmp/r45-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：HEAD 是这一笔的第一个提交 e1f4c624（下一行要求它）；工作树里的改动只许在证据目录、六个文档、work/ 下的四份、docs、docs-public 里
HEAD8=$(git rev-parse --short HEAD)
[ "$HEAD8" = "e1f4c624" ] || { echo "这个入库脚本要在 e1f4c624 上跑（PR #81 的第一个提交）；现在是 $HEAD8"; exit 1; }
ALLOWED=$(mktemp /tmp/r46-allowed.XXXXXX)
printf '%s\n' "$E/" $DOCS work/LEARNINGS.md work/HANDOFF.md work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/tickets/receipts/T28b.md docs/ docs-public/ > "$ALLOWED"
if [ -n "$(git status --porcelain | cut -c4- | grep -v -F -f "$ALLOWED")" ]; then echo "这一笔会动的文件之外还有改动"; git status --porcelain; rm -f "$ALLOWED"; exit 1; fi
rm -f "$ALLOWED"
# 2) m38 重出两遍（定稿），再只比对
python3 $Q/mk38.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M38" | tail -n 1
python3 $Q/mk38.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M38" | tail -n 1
python3 $Q/mk38.py "$R" | tail -n 1
# 3) m37 的 3c 节那一句（第三次复查的 N4）
python3 -B $Q/patch-mk37g.py "$R"
python3 $Q0/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q0/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q0/mk37.py "$R" | tail -n 1
cmp $M37/patches/mk37.py $Q0/mk37.py && echo "树里 m37 的生成脚本和 /tmp/r45-run 的原件相同" || { echo "把改过的 mk37.py 拷回 /tmp/r45-run/mk37.py（它的原件在那里）"; cp -p $M37/patches/mk37.py $Q0/mk37.py; }
# 4) 文档：六个文档退回 ba8a23b7、三份退回 0a080610，依次重放三个脚本
git checkout ba8a23b7 -- $DOCS
git checkout 0a080610 -- work/p10-product-polish/STAGE-REPORT-2026-12-12.md work/HANDOFF.md work/tickets/receipts/T28b.md
python3 $M37/patches/docs-r45b.py "$R" --write --strict-first | tail -n 1
python3 $M37/patches/docs-r45b.py "$R" | tail -n 1
python3 $M37/patches/docs-r45c.py "$R" --write --strict-first | tail -n 1
python3 $M37/patches/docs-r45c.py "$R" | tail -n 1
python3 $Q/docs-r46a.py "$R" --write --strict-first > $Q/docs-r46a.out 2>&1 || { echo "docs-r46a 失败"; tail -n 8 $Q/docs-r46a.out; exit 1; }
echo "docs-r46a --write --strict-first：$(tail -n 1 $Q/docs-r46a.out)"
if [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r46a.out $Q/strict-a.txt; fi
python3 $Q/docs-r46a.py "$R" | tail -n 1
# 5) k086-regen.sh（只读）的结果要和入库的那一份相同
bash $Q0/k086-regen.sh "$R" > $Q/regen-now.out 2>&1
tail -n 1 $Q/regen-now.out
cmp $Q/regen-now.out $M37/tdd/regen.out && echo "k086-regen.sh 的输出和入库的那一份相同"
rm -f $Q/regen-now.out
# 6) 暂存、守卫、全部清单、扫暂存行、m38 再只比对
git add -A
guards | tee $Q/guard-a.txt
grep -q '^42 passed' $Q/guard-a.txt
n=0
for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); n=$((n + 1)); (cd "$d" && sha256sum -c --quiet SHA256SUMS) || { echo "$d 的清单不过"; exit 1; }; done
echo "$n 个带清单的证据目录 sha256sum -c 都是 rc=0"
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk38.py "$R" | tail -n 1
# 7) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M38、核对脚本换成这一笔的 verify-r46.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M38\//' -e 's/verify-r43\.sh/verify-r46.sh/')"
