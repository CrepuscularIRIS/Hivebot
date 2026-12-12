#!/usr/bin/env bash
# 第 42 轮第一笔的入库（在 d4dee199 之上跑；可以重跑：已经一样的不动，有一份不一样的就拒绝）。哪一步失败就停。
# 顺序：复查结论入库 → m32 重出 → 文档脚本 docs-r42a（四个文档先退回 d4dee199 再重放）→ 暂存 → 守卫 → sha256sum -c → 扫暂存行。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M32=$E/m32-post-merge-75-2026-12-12
Q=/tmp/r42-run; run=/tmp/r39-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
same() { [ -e "$1" ] && cmp -s "$1" "$2"; }
put() { # put <m32 里的路径> <源文件>：目标在 HEAD 里有了而且和源文件不一样，或者工作区里有一份不一样的，都不放（H-229）
  if git cat-file -e "HEAD:$M32/$1" 2>/dev/null; then   # 重跑：HEAD 里已有且和源文件相同就不动；不一样才拒绝
    if git show "HEAD:$M32/$1" | cmp -s - "$2"; then echo "已在（HEAD 里，相同）  $1"; return 0; fi
    echo "拒绝：$1 在 HEAD 里已经有了，而且和源文件不一样"; return 1; fi
  if same "$M32/$1" "$2"; then echo "已在（相同）  $1"; return 0; fi
  if [ -e "$M32/$1" ]; then echo "拒绝：$1 工作区里已有一份不一样的"; return 1; fi
  mkdir -p "$(dirname "$M32/$1")"; cp "$2" "$M32/$1"; chmod 600 "$M32/$1"; echo "放入  $1"
}
# 1) 前提：工作树里只有 m32 和四个文档可以不干净
[ -z "$(git status --porcelain | grep -v "$M32/" | grep -v -e "work/LOG.md" -e "work/p10-product-polish/PLAN.md" -e "docs/product/ACCEPTANCE.md" -e "docs-public/RELEASE-NOTES.md")" ] \
  || { echo "m32 和四个文档之外还有改动"; git status --porcelain | grep -v "$M32/"; exit 1; }
python3 /tmp/r41-run/mk31.py "$R" | tail -n 1
# 2) 第 41 轮第二次复查的结论和任务书入库（先查目标路径）
put reviews/recheck41-2.md $run/keep/recheck41-2.md
put reviews/recheck41-2-prompt.md $run/keep/recheck41-2-prompt.md
# 3) m32 重出
python3 $Q/mk32.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M32" | tail -n 1
# 4) 文档：四个文档先退回 d4dee199 的状态，从头重放
git checkout d4dee199 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md
if grep -q '^## 2026-12-12 第 42 轮' work/LOG.md; then S=""; else S="--strict-first"; fi     # 第一次入库（这一节还没有）带 --strict-first
python3 $Q/docs-r42a.py "$R" --write $S > $Q/docs-r42a.out 2>&1 || { echo "docs-r42a 失败"; tail -n 8 $Q/docs-r42a.out; exit 1; }
echo "docs-r42a --write $S：$(tail -n 1 $Q/docs-r42a.out)"
if [ -n "$S" ] && [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r42a.out $Q/strict-a.txt; fi     # 第一次入库时留下的那份不覆盖
grep -v '已有' $Q/docs-r42a.out | tail -n 16
python3 $Q/docs-r42a.py "$R" | tail -n 1
# 5) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard.txt
grep -q '^37 passed' $Q/guard.txt
for d in m1-clean-install-2026-12-09 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk32.py "$R" | tail -n 1
git diff --cached --stat | tail -n 1
echo BUILD RESULT: PASS
