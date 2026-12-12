#!/usr/bin/env bash
# 第 42 轮第一笔的入库（在 d4dee199 之上跑；可以重跑）。哪一步失败就停。
# 重跑时哪些会被覆盖：只有 reviews/ 的文件受 put() 保护（HEAD 里已有而且和源文件不一样、工作区里有一份不一样的，都拒绝）；
#   patches/ 和各个输出文件是 mk32.py --write 按运行目录（/tmp/r39-run、/tmp/r41-run、/tmp/r42-run）里的现状重出的，会直接覆盖——所以暂存之前把
#   patches/ 相对 HEAD 的改动打出来（应当只有这一次有意改的）（第 42 轮只读审查：以前的头注释说成「有一份不一样的就拒绝」）。
# 顺序：复查结论入库 → m32 重出 → 文档脚本 docs-r42a 到 docs-r42f（五个文档先退回 d4dee199 再重放；第二个提交时只有 docs-r42a、四个文档）→ 暂存 → 守卫 → sha256sum -c → 扫暂存行 → 提交之前先核对（第 6 步）。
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
# 1) 前提：工作树里只有 m32 和五个文档可以不干净（第二个提交时是四个；第四个提交的文档脚本开始也改幻觉日志）
[ -z "$(git status --porcelain | grep -v "$M32/" | grep -v -e "work/LOG.md" -e "work/p10-product-polish/PLAN.md" -e "docs/product/ACCEPTANCE.md" -e "docs-public/RELEASE-NOTES.md" -e "docs/product/AI-HALLUCINATION-LOG.md")" ] \
  || { echo "m32 和五个文档之外还有改动"; git status --porcelain | grep -v "$M32/"; exit 1; }
python3 /tmp/r41-run/mk31.py "$R" | tail -n 1
# 2) 第 41 轮第二次复查的结论和任务书入库（先查目标路径）
put reviews/recheck41-2.md $run/keep/recheck41-2.md
put reviews/recheck41-2-prompt.md $run/keep/recheck41-2-prompt.md
put reviews/review-1.md $run/keep/review42-1.md
put reviews/review42-1-prompt.md $run/keep/review42-1-prompt.md
put reviews/recheck42-1-prompt.md $run/keep/recheck42-1-prompt.md
put reviews/recheck42-1b.md $run/keep/recheck42-1b.md
put reviews/recheck42-1b-prompt.md $run/keep/recheck42-1b-prompt.md
put reviews/recheck42-2.md $run/keep/recheck42-2.md
put reviews/recheck42-2-prompt.md $run/keep/recheck42-2-prompt.md
# 2g) 闸的六条路（H-246、H-250）：照跑一遍，old / new 十二行要和入库的那一份规范化后相同（入库的那一份只在第一次用 --freeze 做，之后不动）
bash $Q/gate-test.sh "$R" 2c286ca7 > $Q/gate-test-build.log 2>&1 || { echo "gate-test 没跑完"; tail -n 5 $Q/gate-test-build.log; exit 1; }
tail -n 1 $Q/gate-test-run/gate-test.txt | grep -q '规范化后相同' || { echo "gate-test：重跑的结果和入库的那一份对不上"; tail -n 2 $Q/gate-test-run/gate-test.txt; exit 1; }
echo "gate-test：重跑和入库的那一份规范化后相同"
# 3) m32 重出
python3 $Q/mk32.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M32" | tail -n 1
# 3b) 来源清单的核对（H-248）：拿入库的 mk32.py 做变异，必须拦住；入库的 src-check.txt 量的要就是入库的这一份
bash $Q/src-check.sh "$R" > $Q/src-check-build.log 2>&1 || { echo "src-check：没拦住或没跑完"; cat $Q/src-check-run/out.txt; exit 1; }
grep -q "^结论：拦住了" $Q/src-check-run/out.txt && echo "src-check：拦住了（$(sed -n 2p $Q/src-check-run/out.txt | cut -c1-70)）"
grep -q "$(sha256sum "$M32/patches/mk32.py" | cut -c1-16)" $Q/src-check/out.txt && echo "入库的 src-check.txt 量的就是入库的这一份 mk32.py"
# 3c) m32 再重出一遍（闸和变异的输出进来之后再定稿）
python3 $Q/mk32.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M32" | tail -n 1
# 4) 文档：五个文档先退回 d4dee199 的状态，从头重放（第二个提交时是四个）
git checkout d4dee199 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md
if grep -q '^## 2026-12-12 第 42 轮' work/LOG.md; then S=""; else S="--strict-first"; fi     # 第一次入库（这一节还没有）带 --strict-first
python3 $Q/docs-r42a.py "$R" --write $S > $Q/docs-r42a.out 2>&1 || { echo "docs-r42a 失败"; tail -n 8 $Q/docs-r42a.out; exit 1; }
echo "docs-r42a --write $S：$(tail -n 1 $Q/docs-r42a.out)"
if [ -n "$S" ] && [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r42a.out $Q/strict-a.txt; fi     # 第一次入库时留下的那份不覆盖
grep -v '已有' $Q/docs-r42a.out | tail -n 16
python3 $Q/docs-r42a.py "$R" | tail -n 1
# 4b) 处置只读审查的文档
if grep -qF '处置（第三个和第四个提交）' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r42b.py "$R" --write $S > $Q/docs-r42b.out 2>&1 || { echo "docs-r42b 失败"; tail -n 8 $Q/docs-r42b.out; exit 1; }
echo "docs-r42b --write $S：$(tail -n 1 $Q/docs-r42b.out)"
if [ -n "$S" ]; then cp $Q/docs-r42b.out $Q/strict-b.txt; fi
grep -v '已有' $Q/docs-r42b.out | tail -n 16
python3 $Q/docs-r42b.py "$R" | tail -n 1
# 4c) 第五个提交的文档（更正入库的核对脚本）
if grep -qF '更正（第五个提交）' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r42c.py "$R" --write $S > $Q/docs-r42c.out 2>&1 || { echo "docs-r42c 失败"; tail -n 8 $Q/docs-r42c.out; exit 1; }
echo "docs-r42c --write $S：$(tail -n 1 $Q/docs-r42c.out)"
if [ -n "$S" ]; then cp $Q/docs-r42c.out $Q/strict-c.txt; fi
grep -v '已有' $Q/docs-r42c.out | tail -n 8
python3 $Q/docs-r42c.py "$R" | tail -n 1
# 4d) 第六个提交的文档（验收清单重跑、截图入库）
if grep -qF '**重跑入库的验收清单（作者' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r42d.py "$R" --write $S > $Q/docs-r42d.out 2>&1 || { echo "docs-r42d 失败"; tail -n 8 $Q/docs-r42d.out; exit 1; }
echo "docs-r42d --write $S：$(tail -n 1 $Q/docs-r42d.out)"
if [ -n "$S" ]; then cp $Q/docs-r42d.out $Q/strict-d.txt; fi
grep -v '已有' $Q/docs-r42d.out | tail -n 12
python3 $Q/docs-r42d.py "$R" | tail -n 1
# 4e) 第七个提交的文档（复查 6 条不阻塞的处置）
if grep -qF '**处置（第七个提交）。**' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r42e.py "$R" --write $S > $Q/docs-r42e.out 2>&1 || { echo "docs-r42e 失败"; tail -n 8 $Q/docs-r42e.out; exit 1; }
echo "docs-r42e --write $S：$(tail -n 1 $Q/docs-r42e.out)"
if [ -n "$S" ]; then cp $Q/docs-r42e.out $Q/strict-e.txt; fi
grep -v '已有' $Q/docs-r42e.out | tail -n 12
python3 $Q/docs-r42e.py "$R" | tail -n 1
# 4f) 第八个提交的文档（第二次复查 5 条不阻塞的处置）
if grep -qF '**处置（第八个提交）。**' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r42f.py "$R" --write $S > $Q/docs-r42f.out 2>&1 || { echo "docs-r42f 失败"; tail -n 8 $Q/docs-r42f.out; exit 1; }
echo "docs-r42f --write $S：$(tail -n 1 $Q/docs-r42f.out)"
if [ -n "$S" ]; then cp $Q/docs-r42f.out $Q/strict-f.txt; fi
grep -v '已有' $Q/docs-r42f.out | tail -n 14
python3 $Q/docs-r42f.py "$R" | tail -n 1
echo "入库脚本相对 HEAD 的改动（应当只有这一次有意改的）："; git diff --stat HEAD -- "$M32/patches/" | tail -n 12
# 5) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard.txt
grep -q '^37 passed' $Q/guard.txt
for d in m1-clean-install-2026-12-09 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk32.py "$R" | tail -n 1
# 6) 提交之前先核对：把暂存的树做成一个临时提交，开一个一次性的干净检出，在里面跑入库的核对脚本；不过就不让提交
#    （第 42 轮：坏的核对脚本两次被提交进去——b76d0504、7576d57f——都是提交之后才在干净检出上跑出来，H-241）
#    临时提交（tmp: 核对用的一次性提交）不在任何分支上，留在对象库里等 git gc 回收；一次性的 worktree 不管怎么退出都要删（trap EXIT；
#    复查指出：核对脚本在建 verify.out 之前就失败、或被 SIGTERM 打断时，以前走不到删除那一步；跑的也该是暂存树里那一份，H-246）。
TMPD=$(mktemp -d /tmp/bot-wt/verify-tmp.XXXXXX); rmdir "$TMPD"
TMPC=$(git commit-tree "$(git write-tree)" -p HEAD -m "tmp: 核对用的一次性提交（不入库）")
cleanup_verify_wt() { git worktree remove --force "$TMPD" 2>/dev/null || git worktree prune; }
trap cleanup_verify_wt EXIT
git worktree add -q --detach "$TMPD" "$TMPC" || { echo "开不出核对用的一次性检出"; exit 1; }
rm -rf $Q/verify-precommit
if bash "$TMPD/$M32/patches/verify-r42.sh" "$TMPD" "$Q/verify-precommit" > "$Q/verify-precommit.out" 2>&1; then echo "提交前核对：PASS"; tail -n 1 $Q/verify-precommit.out
else echo "提交前核对：FAIL"; cat "$Q/verify-precommit/verify.out" 2>/dev/null || true; tail -n 5 $Q/verify-precommit.out || true; exit 1; fi
cleanup_verify_wt; trap - EXIT
git diff --cached --stat | tail -n 1
echo BUILD RESULT: PASS
