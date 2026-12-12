#!/usr/bin/env bash
# 第 41 轮第一笔的入库（在 51523a64 之上跑；可以重跑：已经一样的不动，有一份不一样的就拒绝）。哪一步失败就停。
# 顺序：（前提：m30 的用法行改正已在上一笔提交，核对输出在 /tmp/r41-run/verify-m30-2.out）复查结论入库 → m31 重出 → 文档脚本 docs-r41a → 暂存 → 守卫 → sha256sum -c → 扫暂存行。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M30=$E/m30-clone-failure-2026-12-12
M31=$E/m31-post-merge-74-2026-12-12
Q=/tmp/r41-run; run=/tmp/r39-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
same() { [ -e "$1" ] && cmp -s "$1" "$2"; }
put() { # put <m31 里的路径> <源文件>：目标在 HEAD 里已经有了，或者工作区里有一份不一样的，都不放（H-229）
  if git cat-file -e "HEAD:$M31/$1" 2>/dev/null; then echo "拒绝：$1 在 HEAD 里已经有了"; return 1; fi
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
# 4) m31 重出；清理之前对账的输出（H-232）也收进来
python3 $Q/mk31.py "$R" --write | tail -n 1
if [ ! -s $Q/cleanup-guard.txt ]; then
{ echo "# cleanup-guard.sh 对 m30、m31 跑的输出（$(date '+%F %T')；恢复 /tmp/r39-run/postmerge40b/verify2/verify.out 之后；「不在了」的只有示例路径、构建时的工作树和入库脚本的来源文件）"; bash $Q/cleanup-guard.sh "$R" m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12; } > $Q/cleanup-guard.txt
grep -c '不在了' $Q/cleanup-guard.txt
fi
python3 /tmp/r32-run/mksums.py "$M31" | tail -n 1
# 5) 文档（第一遍带 --strict-first）
if grep -q '^## 2026-12-12 第 41 轮' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r41a.py "$R" --write $S > $Q/docs-r41a.out 2>&1; echo "docs-r41a --write $S：$(tail -n 1 $Q/docs-r41a.out)"
[ -n "$S" ] && cp $Q/docs-r41a.out $Q/strict-a.txt
grep -v '已有' $Q/docs-r41a.out | tail -n 16
python3 $Q/docs-r41a.py "$R" | tail -n 1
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
