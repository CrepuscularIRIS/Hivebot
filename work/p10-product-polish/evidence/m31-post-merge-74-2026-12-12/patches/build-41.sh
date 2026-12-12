#!/usr/bin/env bash
# 第 41 轮第一笔的入库（在 51523a64 之上跑；可以重跑）。哪一步失败就停。
# 重跑时哪些会被覆盖：只有 reviews/ 的文件受 put() 保护（HEAD 里已有而且和源文件不一样、工作区里有一份不一样的，都拒绝）；
#   patches/ 和各个输出文件是 mk30.py、mk31.py --write 按运行目录（/tmp/r39-run、/tmp/r41-run）里的现状重出的，会直接覆盖（第 42 轮只读审查：以前的头注释说成「有一份不一样的就拒绝」）。
# 顺序：（前提：m30 的用法行改正已在上一笔提交，核对输出在 /tmp/r41-run/verify-m30-2.out）复查结论入库 → m31 重出 → 文档脚本 docs-r41a、docs-r41b、docs-r41c、docs-r41d → 暂存 → 守卫 → sha256sum -c → 扫暂存行。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M30=$E/m30-clone-failure-2026-12-12
M31=$E/m31-post-merge-74-2026-12-12
Q=/tmp/r41-run; run=/tmp/r39-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
same() { [ -e "$1" ] && cmp -s "$1" "$2"; }
put() { # put <m31 里的路径> <源文件>：目标在 HEAD 里已经有了而且和源文件不一样，或者工作区里有一份不一样的，都不放（H-229）
  if git cat-file -e "HEAD:$M31/$1" 2>/dev/null; then   # 重跑：HEAD 里已有且和源文件相同就不动；不一样才拒绝
    if git show "HEAD:$M31/$1" | cmp -s - "$2"; then echo "已在（HEAD 里，相同）  $1"; return 0; fi
    echo "拒绝：$1 在 HEAD 里已经有了，而且和源文件不一样"; return 1; fi
  if same "$M31/$1" "$2"; then echo "已在（相同）  $1"; return 0; fi
  if [ -e "$M31/$1" ]; then echo "拒绝：$1 工作区里已有一份不一样的"; return 1; fi
  mkdir -p "$(dirname "$M31/$1")"; cp "$2" "$M31/$1"; chmod 600 "$M31/$1"; echo "放入  $1"
}
# 1) 前提：m30 的用法行改正已经提交（上一笔），它的核对脚本（六步）在那一笔的干净检出上的输出在
[ -z "$(git status --porcelain | grep -v "$M31/" | grep -v -e "work/LOG.md" -e "docs/product/AI-HALLUCINATION-LOG.md" -e "work/p10-product-polish/PLAN.md" -e "docs/product/ACCEPTANCE.md" -e "docs-public/RELEASE-NOTES.md")" ] \
  || { echo "m31 和五个文档之外还有改动（m30 的用法行改正要先提交）"; git status --porcelain | grep -v "$M31/" | grep -v -e "work/LOG.md" -e "docs/product/AI-HALLUCINATION-LOG.md" -e "work/p10-product-polish/PLAN.md" -e "docs/product/ACCEPTANCE.md" -e "docs-public/RELEASE-NOTES.md"; exit 1; }
grep -q 'VERIFY RESULT: PASS' $Q/verify-m30-2.out
python3 $run/mk30.py "$R" | tail -n 1
# 3) 第五个提交的复查结论和任务书入库（先查目标路径）
put reviews/recheck40-4.md $run/keep/recheck40-4.md
put reviews/recheck40-4-prompt.md $run/keep/recheck40-4-prompt.md
put reviews/review-1.md $run/keep/review41-1.md
put reviews/review41-1-prompt.md $run/keep/review41-1-prompt.md
put reviews/recheck-1.md $run/keep/recheck41-1.md
put reviews/recheck41-1-prompt.md $run/keep/recheck41-1-prompt.md
# 4) m31 重出；清理之前对账的输出（H-232）也收进来
python3 $Q/mk31.py "$R" --write | tail -n 1
if [ ! -s $Q/cleanup-guard.txt ]; then
{ echo "# cleanup-guard.sh 对 m30、m31 跑的输出（$(date '+%F %T')；恢复 /tmp/r39-run/postmerge40b/verify2/verify.out 之后；「不在了」的只有示例路径、构建时的工作树和入库脚本的来源文件）"; bash $Q/cleanup-guard.sh "$R" m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12; } > $Q/cleanup-guard.txt
grep -c '不在了' $Q/cleanup-guard.txt
fi
python3 /tmp/r32-run/mksums.py "$M31" | tail -n 1
# 5) 文档：五个文档先退回 51523a64 的状态，从头重放（docs-r41a.py 只认 51523a64 里和它自己写的行；第二个提交改过的行它找不到）
git checkout 51523a64 -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md
if grep -q '^## 2026-12-12 第 41 轮' work/LOG.md; then S="--strict-first"; else S=""; fi
python3 $Q/docs-r41a.py "$R" --write $S > $Q/docs-r41a.out 2>&1; echo "docs-r41a --write $S：$(tail -n 1 $Q/docs-r41a.out)"
if [ -n "$S" ] && [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r41a.out $Q/strict-a.txt; fi     # 第一次入库时留下的那份不覆盖
grep -v '已有' $Q/docs-r41a.out | tail -n 16
python3 $Q/docs-r41a.py "$R" | tail -n 1
# 5b) 第二个提交的文档（处置只读审查；更新说明最上面开一节）
if grep -qF '6 条都改掉' work/LOG.md; then S=""; else S="--strict-first"; fi     # 第 40 轮也有「处置（第二个提交）」一段，认正文
python3 $Q/docs-r41b.py "$R" --write $S > $Q/docs-r41b.out 2>&1; echo "docs-r41b --write $S：$(tail -n 1 $Q/docs-r41b.out)"
if [ -n "$S" ]; then cp $Q/docs-r41b.out $Q/strict-b.txt; fi
grep -v '已有' $Q/docs-r41b.out | tail -n 16
python3 $Q/docs-r41b.py "$R" | tail -n 1
# 5c) 第四个提交的文档（更正入库的核对脚本）
if grep -qF '更正（第四个提交）' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r41c.py "$R" --write $S > $Q/docs-r41c.out 2>&1 || { echo "docs-r41c 失败"; tail -n 6 $Q/docs-r41c.out; exit 1; }
echo "docs-r41c --write $S：$(tail -n 1 $Q/docs-r41c.out)"
if [ -n "$S" ]; then cp $Q/docs-r41c.out $Q/strict-c.txt; fi
grep -v '已有' $Q/docs-r41c.out | tail -n 6
python3 $Q/docs-r41c.py "$R" | tail -n 1
# 5d) 第五个提交的文档（复查 4 条不阻塞的处置）
if grep -qF '**处置（第五个提交）。** 4 条都改掉' work/LOG.md; then S=""; else S="--strict-first"; fi     # 第 40 轮也有「处置（第五个提交）」一段，连正文的开头一起认
python3 $Q/docs-r41d.py "$R" --write $S > $Q/docs-r41d.out 2>&1 || { echo "docs-r41d 失败"; tail -n 6 $Q/docs-r41d.out; exit 1; }
echo "docs-r41d --write $S：$(tail -n 1 $Q/docs-r41d.out)"
if [ -n "$S" ]; then cp $Q/docs-r41d.out $Q/strict-d.txt; fi
grep -v '已有' $Q/docs-r41d.out | tail -n 12
python3 $Q/docs-r41d.py "$R" | tail -n 1
# 6) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard.txt
grep -q '^37 passed' $Q/guard.txt
for d in m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m1-clean-install-2026-12-09; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk31.py "$R" | tail -n 1
python3 $run/mk30.py "$R" | tail -n 1
git diff --cached --stat | tail -n 1
echo BUILD RESULT: PASS
