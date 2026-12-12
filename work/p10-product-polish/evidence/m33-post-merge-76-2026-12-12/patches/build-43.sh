#!/usr/bin/env bash
# 第 43 轮第一笔的入库（在 80aeb909 之上跑；可以重跑）。哪一步失败就停。
# 重跑时哪些会被覆盖：只有 reviews/ 的文件受 put() 保护（HEAD 里已有而且和源文件不一样、工作区里有一份不一样的，都拒绝）；
#   patches/ 和各个输出文件是 mk33.py --write 按运行目录（/tmp/r39-run、/tmp/r42-run、/tmp/r43-run）里的现状重出的，会直接覆盖——所以暂存之前把
#   patches/ 相对 HEAD 的改动打出来。入库的 gate-test.txt、src-check.txt 是冻结的那一份（第一次用 --freeze 做的），重跑只比不改。
# 顺序：复查结论入库 → 闸的六条路照跑一遍并和入库的那一份比 → m33 重出 → 来源清单的变异（拦不住就停）→ m33 再重出 → 文档 → 暂存 → 守卫 → 清单 → 扫暂存行 → 提交之前先核对。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M33=$E/m33-post-merge-76-2026-12-12
Q=/tmp/r43-run; run=/tmp/r39-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
same() { [ -e "$1" ] && cmp -s "$1" "$2"; }
put() { # put <m33 里的路径> <源文件>：目标在 HEAD 里有了而且和源文件不一样，或者工作区里有一份不一样的，都不放（H-229）
  if git cat-file -e "HEAD:$M33/$1" 2>/dev/null; then
    if git show "HEAD:$M33/$1" | cmp -s - "$2"; then echo "已在（HEAD 里，相同）  $1"; return 0; fi
    echo "拒绝：$1 在 HEAD 里已经有了，而且和源文件不一样"; return 1; fi
  if same "$M33/$1" "$2"; then echo "已在（相同）  $1"; return 0; fi
  if [ -e "$M33/$1" ]; then echo "拒绝：$1 工作区里已有一份不一样的"; return 1; fi
  mkdir -p "$(dirname "$M33/$1")"; cp "$2" "$M33/$1"; chmod 600 "$M33/$1"; echo "放入  $1"
}
# 1) 前提：工作树里只有 m33 和五个文档可以不干净
[ -z "$(git status --porcelain | grep -v "$M33/" | grep -v -e "work/LOG.md" -e "work/p10-product-polish/PLAN.md" -e "docs/product/ACCEPTANCE.md" -e "docs-public/RELEASE-NOTES.md" -e "docs/product/AI-HALLUCINATION-LOG.md")" ] \
  || { echo "m33 和五个文档之外还有改动"; git status --porcelain | grep -v "$M33/"; exit 1; }
# 2) 第 42 轮第三次复查的结论和任务书入库（先查目标路径）
put reviews/recheck42-3.md $run/keep/recheck42-3.md
put reviews/recheck42-3-prompt.md $run/keep/recheck42-3-prompt.md
# 2g) 闸的六条路（H-246、H-250、H-255）：照跑一遍，old / new 十二行要和入库的那一份规范化后相同。改后的那一段先取运行目录里的入库脚本（m33 还没重出来），取不出来再取 m33 里入库的那一份
if [ -f "$M33/patches/build-43.sh" ]; then bash $Q/gate-test.sh "$R" 2c286ca7 > $Q/gate-test-build.log 2>&1
else bash $Q/gate-test.sh "$R" 2c286ca7 $Q/build-43.sh > $Q/gate-test-build.log 2>&1; fi \
  || { echo "gate-test 没跑完"; tail -n 5 $Q/gate-test-build.log; exit 1; }
tail -n 1 $Q/gate-test-run/gate-test.txt | grep -q '规范化后相同' || { echo "gate-test：重跑的结果和入库的那一份对不上"; tail -n 2 $Q/gate-test-run/gate-test.txt; exit 1; }
echo "gate-test：重跑和入库的那一份规范化后相同"
# 3) m33 重出
python3 $Q/mk33.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M33" | tail -n 1
# 3b) 来源清单的核对（H-248）：拿 m33 里入库的 mk33.py 做变异，拦不住就停；入库的 src-check.txt 量的要就是入库的这一份，对不上也停（第三次复查的不阻塞第 3 条，H-256）
bash $Q/src-check.sh "$R" "$M33/patches/mk33.py" > $Q/src-check-build.log 2>&1 || { echo "src-check：没拦住或没跑完"; cat $Q/src-check-run/out.txt; exit 1; }
grep -q "^结论：拦住了" $Q/src-check-run/out.txt || { echo "src-check：没拦住"; cat $Q/src-check-run/out.txt; exit 1; }
echo "src-check：拦住了（$(sed -n 2p $Q/src-check-run/out.txt | cut -c1-60)）"
S16=$(sha256sum "$M33/patches/mk33.py" | cut -c1-16)
grep -q "$S16" $Q/src-check/out.txt || { echo "入库的 src-check.txt 量的不是入库的这一份 mk33.py（入库的那一份记的是别的 sha16；现在是 $S16）"; exit 1; }
echo "入库的 src-check.txt 量的就是入库的这一份 mk33.py（$S16）"
# 3c) m33 再重出一遍（定稿）
python3 $Q/mk33.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M33" | tail -n 1
# 4) 文档：五个文档先退回 80aeb909 的状态，从头重放
git checkout 80aeb909 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md
if grep -qF '## 2026-12-12 第 43 轮' work/LOG.md; then S=""; else S="--strict-first"; fi
python3 $Q/docs-r43a.py "$R" --write $S > $Q/docs-r43a.out 2>&1 || { echo "docs-r43a 失败"; tail -n 8 $Q/docs-r43a.out; exit 1; }
echo "docs-r43a --write $S：$(tail -n 1 $Q/docs-r43a.out)"
if [ -n "$S" ] && [ ! -f $Q/strict-a.txt ]; then cp $Q/docs-r43a.out $Q/strict-a.txt; fi
grep -v '已有' $Q/docs-r43a.out | tail -n 18
python3 $Q/docs-r43a.py "$R" | tail -n 1
echo "入库脚本相对 HEAD 的改动（第一次入库时 m33 还不在 HEAD 里，这一行是全量）："; git diff --stat HEAD -- "$M33/patches/" | tail -n 12
# 5) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $Q/guard.txt
grep -q '^37 passed' $Q/guard.txt
for d in m1-clean-install-2026-12-09 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $Q/mk33.py "$R" | tail -n 1
# 6) 提交之前先核对：把暂存的树做成一个临时提交，开一个一次性的干净检出，在里面跑暂存树里那份核对脚本；不过就不让提交。
#    一次性的 worktree 不管怎么退出都要删（trap EXIT；SIGKILL 除外——进程被直接杀掉就没有机会收尾，H-251）；临时提交不在任何分支上，留在对象库里等 git gc 回收。
TMPD=$(mktemp -d /tmp/bot-wt/verify-tmp.XXXXXX); rmdir "$TMPD"
TMPC=$(git commit-tree "$(git write-tree)" -p HEAD -m "tmp: 核对用的一次性提交（不入库）")
cleanup_verify_wt() { git worktree remove --force "$TMPD" 2>/dev/null || git worktree prune; }
trap cleanup_verify_wt EXIT
git worktree add -q --detach "$TMPD" "$TMPC" || { echo "开不出核对用的一次性检出"; exit 1; }
rm -rf $Q/verify-precommit
if bash "$TMPD/$M33/patches/verify-r43.sh" "$TMPD" "$Q/verify-precommit" > "$Q/verify-precommit.out" 2>&1; then echo "提交前核对：PASS"; tail -n 1 $Q/verify-precommit.out
else echo "提交前核对：FAIL"; cat "$Q/verify-precommit/verify.out" 2>/dev/null || true; tail -n 5 $Q/verify-precommit.out || true; exit 1; fi
cleanup_verify_wt; trap - EXIT
git diff --cached --stat | tail -n 1
echo BUILD RESULT: PASS
