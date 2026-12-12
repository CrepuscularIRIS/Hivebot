#!/usr/bin/env bash
# 第 43 轮收尾这一笔（PR #78：PR #77 合并后的回测和入库的验收清单整遍重跑，证据页 m35 和文档）的入库（在 4eedec91 之上跑；可以重跑）。哪一步失败就停。
# 重跑时哪些会被覆盖：m35 的各个文件是 mk35.py --write 按运行目录（/tmp/r43-run）里的现状重出的，会直接覆盖；六个文档先退回 4eedec91 再重放。
# 顺序：前提 → m35 重出并出清单 → m35 再重出一遍（定稿）→ 六个文档退回 4eedec91、跑 docs-r43e.py（先严跑再干跑）→ 暂存 → 守卫 → 十二个目录的清单 → 扫暂存行 → 提交之前先核对。
#   提交之前先核对那一段不在这里重抄：原样取 m33 入库的 build-43.sh 里那一段（m33 第 4 节用六条路实测过的），只把页名和核对脚本名换成这一笔的。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M35=$E/m35-post-merge-77-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r43-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：工作树里只有 m35 和六个文档可以不干净；HEAD 是合并提交
[ -z "$(git status --porcelain | cut -c4- | grep -v "$M35/" | grep -v -F -x -f <(printf '%s\n' $DOCS))" ] || { echo "m35 和六个文档之外还有改动"; git status --porcelain; exit 1; }
[ "$(git rev-parse --short HEAD)" = "4eedec91" ] || { echo "这个入库脚本要在 4eedec91 上跑（PR #77 的合并提交）；现在是 $(git rev-parse --short HEAD)"; exit 1; }
# 2) m35 重出（出 README、拷文件；里面核对读数和输出文件对得上）
python3 $Q/mk35.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M35" | tail -n 1
# 2b) 再重出一遍（定稿）
python3 $Q/mk35.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M35" | tail -n 1
# 3) 文档：六个文档先退回 4eedec91 的状态，重放
git checkout 4eedec91 -- $DOCS
if grep -qF '**合并（作者；PR #77' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r43e.py "$R" --write $S > $Q/docs-r43e.out 2>&1 || { echo "docs-r43e 失败"; tail -n 8 $Q/docs-r43e.out; exit 1; }
echo "docs-r43e --write $S：$(tail -n 1 $Q/docs-r43e.out)"
if [ -n "$S" ] && [ ! -f $Q/strict-e.txt ]; then cp $Q/docs-r43e.out $Q/strict-e.txt; fi
grep -v '已有' $Q/docs-r43e.out | tail -n 22
python3 $Q/docs-r43e.py "$R" | tail -n 1
# 4) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard-e.txt
grep -q '^37 passed' $Q/guard-e.txt
for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk35.py "$R" | tail -n 1
# 5) 提交之前先核对：取 m33 入库的 build-43.sh 里那一段原文，只换两个名字，在当前 shell 里执行
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M35、verify-r43.sh 换成 verify-r37.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M35\//' -e 's/verify-r43\.sh/verify-r37.sh/')"
