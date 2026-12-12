#!/usr/bin/env bash
# PR #78 第三个提交（复查 review44-2 三条不阻塞的处置）的入库：在 b21575cf 之上跑；可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：m35 的文件是 mk35.py --write 按运行目录（/tmp/r43-run）里的现状重出的（README 重写、SHA256SUMS 重出）；
#   六个文档先退回 4eedec91 的状态，再依次重放 docs-r43e.py（第一个提交的）、docs-r43f.py（第二个提交的）、docs-r43g.py（第三个提交的）。
# 顺序：前提 → m35 重出并出清单（两遍）→ 文档重放（e 严跑；f、g 先严跑再干跑）→ 暂存 → 守卫 → 十二个目录的清单 → 扫暂存行 → mk35 干跑
#   → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的）。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M35=$E/m35-post-merge-77-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r43-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：工作树里只有 m35 和六个文档可以不干净；HEAD 是第二个提交
[ -z "$(git status --porcelain | cut -c4- | grep -v "$M35/" | grep -v -F -x -f <(printf '%s\n' $DOCS))" ] || { echo "m35 和六个文档之外还有改动"; git status --porcelain; exit 1; }
[ "$(git rev-parse --short HEAD)" = "b21575cf" ] || { echo "这个入库脚本要在 b21575cf 上跑（PR #78 的第二个提交）；现在是 $(git rev-parse --short HEAD)"; exit 1; }
# 2) m35 重出两遍（定稿）
python3 $Q/mk35.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M35" | tail -n 1
python3 $Q/mk35.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M35" | tail -n 1
# 3) 文档：退回 4eedec91 的状态，依次重放三个提交的脚本
git checkout 4eedec91 -- $DOCS
python3 $Q/docs-r43e.py "$R" --write --strict-first > $Q/docs-r43e-3.out 2>&1 || { echo "docs-r43e 失败"; tail -n 8 $Q/docs-r43e-3.out; exit 1; }
echo "docs-r43e --write --strict-first：$(tail -n 1 $Q/docs-r43e-3.out)"
python3 $Q/docs-r43f.py "$R" --write --strict-first > $Q/docs-r43f-2.out 2>&1 || { echo "docs-r43f 失败"; tail -n 8 $Q/docs-r43f-2.out; exit 1; }
echo "docs-r43f --write --strict-first：$(tail -n 1 $Q/docs-r43f-2.out)"
python3 $Q/docs-r43g.py "$R" --write --strict-first > $Q/docs-r43g.out 2>&1 || { echo "docs-r43g 失败"; tail -n 8 $Q/docs-r43g.out; exit 1; }
echo "docs-r43g --write --strict-first：$(tail -n 1 $Q/docs-r43g.out)"
if [ ! -f $Q/strict-g.txt ]; then cp $Q/docs-r43g.out $Q/strict-g.txt; fi
grep -v '已有' $Q/docs-r43g.out | tail -n 16
python3 $Q/docs-r43g.py "$R" | tail -n 1
# 4) 暂存、守卫、清单、扫暂存行、mk35 干跑
git add -A
guards | tee $Q/guard-g.txt
grep -q '^37 passed' $Q/guard-g.txt
for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk35.py "$R" | tail -n 1
python3 $Q/ext-test.py "$R" | tee $Q/ext-test.out | tail -n 5      # M3：树外的原件不在、被改过各会怎样
grep -q '^EXT TEST: PASS' $Q/ext-test.out
# 5) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M35、verify-r43.sh 换成 verify-r39.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M35\//' -e 's/verify-r43\.sh/verify-r39.sh/')"
