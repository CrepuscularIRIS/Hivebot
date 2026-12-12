#!/usr/bin/env bash
# PR #79（第 44 轮第一笔：PR #78 的合并记录和合并后的回测）的入库：在 f095e31f 之上跑；可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：m36 的文件是 mk36.py --write 按运行目录（/tmp/r43-run 的回测原件、/tmp/r44-run 的脚本）里的现状重出的（README 重写、SHA256SUMS 重出）；
#   六个文档先退回 f095e31f 的状态，再重放 docs-r44a.py（先严跑再干跑）。
# 顺序：前提 → m36 重出并出清单（两遍）→ 文档重放 → 暂存 → 守卫 → 十三个目录的清单 → 扫暂存行 → mk36 干跑
#   → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的）。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M36=$E/m36-post-merge-78-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r44-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：工作树里只有 m36 和六个文档可以不干净；HEAD 是 PR #78 的合并提交
[ -z "$(git status --porcelain | cut -c4- | grep -v "$M36/" | grep -v -F -x -f <(printf '%s\n' $DOCS))" ] || { echo "m36 和六个文档之外还有改动"; git status --porcelain; exit 1; }
[ "$(git rev-parse --short HEAD)" = "f095e31f" ] || { echo "这个入库脚本要在 f095e31f 上跑（PR #78 的合并提交）；现在是 $(git rev-parse --short HEAD)"; exit 1; }
# 2) m36 重出两遍（定稿）
python3 $Q/mk36.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M36" | tail -n 1
python3 $Q/mk36.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M36" | tail -n 1
# 3) 文档：退回 f095e31f 的状态，重放这一笔的脚本（先严跑再干跑）
git checkout f095e31f -- $DOCS
python3 $Q/docs-r44a.py "$R" --write --strict-first > $Q/docs-r44a.out 2>&1 || { echo "docs-r44a 失败"; tail -n 8 $Q/docs-r44a.out; exit 1; }
echo "docs-r44a --write --strict-first：$(tail -n 1 $Q/docs-r44a.out)"
if [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r44a.out $Q/strict-a.txt; fi
grep -v '已有' $Q/docs-r44a.out | tail -n 16
python3 $Q/docs-r44a.py "$R" | tail -n 1
# 4) 暂存、守卫、清单、扫暂存行、mk36 干跑
git add -A
guards | tee $Q/guard-a.txt
grep -q '^37 passed' $Q/guard-a.txt
for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12 m36-post-merge-78-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk36.py "$R" | tail -n 1
# 5) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M36、verify-r43.sh 换成 verify-r40.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M36\//' -e 's/verify-r43\.sh/verify-r40.sh/')"
