#!/usr/bin/env bash
# PR #80 第一个提交（第 45 轮第一笔：PR #79 的合并记录和合并后的回测、K-086 落成文档守卫）的入库：在 f86ad56a 之上跑；可以重跑。哪一步失败就停。
# 重跑时哪些会被覆盖：六个文档先退回 f86ad56a 的状态，再重放 docs-r45a.py；m37 的文件是 mk37.py --write 按运行目录（/tmp/r45-run、/tmp/r44-run）里的现状重出的（README 重写、SHA256SUMS 重出）。
# 六个旧页（m20、m29、m30、m32、m33、m34）的改动不在这里做：它们是 patch-mk-old.py 和各页自己的 mk 脚本做的（README、mk 脚本、SHA256SUMS 各一处），这里只核对。
# 顺序：前提 → 文档重放（严跑、干跑）→ k086-regen.sh → m37 重出两遍（定稿）、只比对 → 暂存 → 四个文档守卫 → 十四个目录的清单 → 扫暂存行 → mk37 再只比对
#   → 提交之前先核对（原样取 m33 入库的 build-43.sh 里那一段，只把页名换成这一笔的）。
# 文档守卫排在 m37 重出之后：ACCEPTANCE §4 已经点到 m37，守卫要那一页在树里才过。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M37=$E/m37-stage-close-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r45-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：HEAD 是 PR #79 的合并提交；工作树里只有这一笔会动的东西可以不干净（六个文档、新测试、六个旧页各自的两个或三个文件、m37）
HEAD8=$(git rev-parse --short HEAD)
[ "$HEAD8" = "f86ad56a" ] || { echo "这个入库脚本要在 f86ad56a 上跑（PR #79 的合并提交）；现在是 $HEAD8"; exit 1; }
ALLOWED=$(mktemp /tmp/r45-allowed.XXXXXX)
{ printf '%s\n' $DOCS scripts/tests/evidence_readme_sources_test.py work/p10-product-polish/evidence/m20-newcomer-walk-2-2026-12-10/README.md work/p10-product-polish/evidence/m20-newcomer-walk-2-2026-12-10/SHA256SUMS work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/README.md work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/SHA256SUMS work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/patches/mk29.py work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/README.md work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/SHA256SUMS work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/mk30.py work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/README.md work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/SHA256SUMS work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/mk32.py work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/README.md work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/SHA256SUMS work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/mk33.py work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md work/p10-product-polish/evidence/m34-k083-2026-12-12/SHA256SUMS work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py
} > "$ALLOWED"
if [ -n "$(git status --porcelain | cut -c4- | grep -v "^$M37/" | grep -v -F -x -f "$ALLOWED")" ]; then echo "这一笔会动的文件之外还有改动"; git status --porcelain; rm -f "$ALLOWED"; exit 1; fi
rm -f "$ALLOWED"
# 2) 文档：退回 f86ad56a 的状态，重放这一笔的脚本
git checkout f86ad56a -- $DOCS
python3 $Q/docs-r45a.py "$R" --write --strict-first > $Q/docs-r45a.out 2>&1 || { echo "docs-r45a 失败"; tail -n 8 $Q/docs-r45a.out; exit 1; }
echo "docs-r45a --write --strict-first：$(tail -n 1 $Q/docs-r45a.out)"
if [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r45a.out $Q/strict-a.txt; fi
grep -v '已有' $Q/docs-r45a.out | tail -n 20
python3 $Q/docs-r45a.py "$R" | tail -n 1
# 3) k086-regen.sh（只读：五个重出的页只比对、六个清单、m31 的方法）→ m37 重出两遍（定稿），再只比对
bash $Q/k086-regen.sh "$R" > $Q/tdd/regen.out 2>&1
tail -n 1 $Q/tdd/regen.out
grep -q '^REGEN RESULT: PASS' $Q/tdd/regen.out
python3 $Q/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q/mk37.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M37" | tail -n 1
python3 $Q/mk37.py "$R" | tail -n 1
# 4) 暂存、守卫、清单、扫暂存行、mk37 再只比对
git add -A
guards | tee $Q/guard-a.txt
grep -q '^42 passed' $Q/guard-a.txt
for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m20-newcomer-walk-2-2026-12-10 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12 m36-post-merge-78-2026-12-12 m37-stage-close-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk37.py "$R" | tail -n 1
# 5) 提交之前先核对
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M37（核对脚本同名，都是 verify-r43.sh）"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M37\//')"
