#!/usr/bin/env bash
# 第 43 轮第六个提交（第五个提交的复查 review43-2 的 6 条不阻塞的处置）的入库（在 a8f2b8ca 之上跑；可以重跑）。哪一步失败就停。
# 和 build-45.sh 同一个顺序。这个提交只动 m34 和文档：工作树里除了 m34 和六个文档，别的都要是干净的。
#   三个文档脚本各对着自己那个提交的 m34：docs-r43b.py 对着 a695af73 的、docs-r43c.py 对着 a8f2b8ca 的（它们自己的断言里写着当时的红和变异的数），
#   跑之前用 git checkout 把 m34 退回那两个提交；docs-r43d.py 对着重出来的 m34。
#   m34 的 README、SHA256SUMS、patches/、mut/ 先删掉再按运行目录（/tmp/r43-run）里的现状重出；删之前先把 HEAD 里这些文件的名字列出来看一眼。
# 顺序：前提 → 文档退回 ae0bedae、依次跑 docs-r43b.py、docs-r43c.py → 列出并删掉要重出的 m34 文件 → m34 重出并出清单 → m34 再重出一遍（定稿）→
#   docs-r43d.py 严跑、干跑 → 暂存 → 守卫 → 十一个目录的清单 → 扫暂存行 → 提交之前先核对。
#   提交之前先核对那一段不在这里重抄：原样取 m33 入库的 build-43.sh 里那一段，只把页名和核对脚本名换成这一笔的。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M34=$E/m34-k083-2026-12-12
M33=$E/m33-post-merge-76-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
Q=/tmp/r43-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
# 1) 前提：工作树里只有 m34 和六个文档可以不干净；HEAD 是第五个提交
[ -z "$(git status --porcelain | cut -c4- | grep -v "$M34/" | grep -v -F -x -f <(printf '%s\n' $DOCS))" ] || { echo "m34 和六个文档之外还有改动"; git status --porcelain; exit 1; }
[ "$(git rev-parse --short HEAD)" = "a8f2b8ca" ] || { echo "这个入库脚本要在 a8f2b8ca 上跑（第五个提交）；现在是 $(git rev-parse --short HEAD)"; exit 1; }
# 1b) 文档退回 ae0bedae，三个文档脚本各对着自己那个提交的 m34
git checkout ae0bedae -- $DOCS
git checkout a695af73 -- "$M34"
if grep -qF '**K-083 修完（第 43 轮' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r43b.py "$R" --write $S > $Q/docs-r43b.out 2>&1 || { echo "docs-r43b 失败"; tail -n 8 $Q/docs-r43b.out; exit 1; }
echo "docs-r43b --write $S：$(tail -n 1 $Q/docs-r43b.out)"
git checkout a8f2b8ca -- "$M34"
if grep -qF '**只读审查（review-r43a' work/LOG.md; then S2=""; else S2="--strict-first"; fi
python3 $Q/docs-r43c.py "$R" --write $S2 > $Q/docs-r43c.out 2>&1 || { echo "docs-r43c 失败"; tail -n 8 $Q/docs-r43c.out; exit 1; }
echo "docs-r43c --write $S2：$(tail -n 1 $Q/docs-r43c.out)"
# 2) 列出 HEAD 里要重出的 m34 文件，看一眼，删掉
STALE="$(git ls-tree -r --name-only HEAD -- "$M34/README.md" "$M34/SHA256SUMS" "$M34/patches" "$M34/mut")"
echo "HEAD 里要重出的 m34 文件（$(printf '%s\n' "$STALE" | wc -l) 个）："; printf '%s\n' "$STALE" | sed "s|$M34/|  |"
[ "$(printf '%s\n' "$STALE" | wc -l)" = 23 ] || { echo "要重出的文件不是 23 个（README、SHA256SUMS、patches 里 11 个、mut 里 10 个）：入库脚本停下来看一眼"; exit 1; }
rm -f "$M34/README.md" "$M34/SHA256SUMS" "$M34"/patches/* "$M34"/mut/*
# 3) m34 重出（出 README、拷文件；里面核对两份改法记录可重放、数和输出文件对得上）
python3 $Q/mk34.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M34" | tail -n 1
# 3c) 再重出一遍（定稿）
python3 $Q/mk34.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M34" | tail -n 1
# 4) 这一笔的文档脚本：先严跑，再干跑
if grep -qF '**复查（review43-2' work/LOG.md; then S3=""; else S3="--strict-first"; fi
python3 $Q/docs-r43d.py "$R" --write $S3 > $Q/docs-r43d.out 2>&1 || { echo "docs-r43d 失败"; tail -n 8 $Q/docs-r43d.out; exit 1; }
echo "docs-r43d --write $S3：$(tail -n 1 $Q/docs-r43d.out)"
if [ -n "$S3" ] && [ ! -f $Q/strict-d.txt ]; then cp $Q/docs-r43d.out $Q/strict-d.txt; fi
grep -v '已有' $Q/docs-r43d.out | tail -n 22
python3 $Q/docs-r43d.py "$R" | tail -n 1
echo "入库脚本相对 HEAD 的改动："; git diff --stat HEAD -- "$M34/patches/" | tail -n 14
# 5) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard-d.txt
grep -q '^37 passed' $Q/guard-d.txt
for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk34.py "$R" | tail -n 1
# 6) 提交之前先核对：取 m33 入库的 build-43.sh 里那一段原文，只换两个名字，在当前 shell 里执行
SEG="$(sed -n '/^# 6) 提交之前先核对/,$p' "$M33/patches/build-43.sh")"
[ -n "$SEG" ] && [ "$(printf '%s\n' "$SEG" | grep -c 'verify-r43\.sh')" = 1 ] && [ "$(printf '%s\n' "$SEG" | grep -c '提交前核对：PASS')" = 1 ] && [ "$(printf '%s\n' "$SEG" | tail -n 1)" = "echo BUILD RESULT: PASS" ] || { echo "取不到 m33 入库脚本里那一段，或者它的样子变了"; exit 1; }
echo "提交之前先核对那一段取自 $M33/patches/build-43.sh 里提交着的那一份，只把 M33 换成 M34、verify-r43.sh 换成 verify-r36.sh"
eval "$(printf '%s\n' "$SEG" | sed -e 's/\$M33\//\$M34\//' -e 's/verify-r43\.sh/verify-r36.sh/')"
