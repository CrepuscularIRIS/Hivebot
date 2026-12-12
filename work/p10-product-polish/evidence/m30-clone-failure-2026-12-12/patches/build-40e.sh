#!/usr/bin/env bash
# 第 40 轮第五个提交的入库（在第四个提交 8420f345 之上跑；可以重跑：已经一样的不动，有一份不一样的就拒绝）。哪一步失败就停。
# 顺序：取回被盖掉的复查结论 → 这一份的复查各放到不重名的路径上 → 文档脚本 docs-r40f → m30 重出和清单 → 新自查的试验 → 再重出 → 暂存 → 守卫 → sha256sum -c → 扫暂存行。
set -euo pipefail
R="$1"; cd "$R"
E=work/p10-product-polish/evidence
M=$E/m30-clone-failure-2026-12-12
run=/tmp/r39-run
GUARDS="scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py"
guards() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider $GUARDS 2>&1 | tail -n 1; }
same() { [ -e "$1" ] && cmp -s "$1" "$2"; }
put() { # put <m30 里的路径> <源文件>：目标在 HEAD 里已经有了，或者工作区里有一份不一样的，都不放（H-229）
  if git cat-file -e "HEAD:$M/$1" 2>/dev/null; then echo "拒绝：$1 在 HEAD 里已经有了"; return 1; fi
  if same "$M/$1" "$2"; then echo "已在（相同）  $1"; return 0; fi
  if [ -e "$M/$1" ]; then echo "拒绝：$1 工作区里已有一份不一样的"; return 1; fi
  cp "$2" "$M/$1"; chmod 600 "$M/$1"; echo "放入  $1"
}
# 1) 取回第 39 轮那份复查结论（review-r39c 对 3f4d5fab 的；第四个提交把它盖掉了）
git show 1bcc33eb:$M/reviews/recheck-2.md > "$run/recheck-2.at-1bcc33eb.md"
if ! same "$M/reviews/recheck-2.md" "$run/recheck-2.at-1bcc33eb.md"; then git checkout 1bcc33eb -- $M/reviews/recheck-2.md; echo "取回  reviews/recheck-2.md"; else echo "已在（相同）  reviews/recheck-2.md"; fi
got=$(sha256sum "$M/reviews/recheck-2.md" | cut -c1-16); echo "$got reviews/recheck-2.md（应为 7f31e574fdff8b17）"; [ "$got" = 7f31e574fdff8b17 ]
# 2) 这一份的第三、第四次复查，各放在不重名的路径上；任务书不覆盖
put reviews/recheck40-2.md /tmp/r40-review1/recheck-2.md
put reviews/recheck40-3.md /tmp/r40-review1/recheck-3.md
if [ -e $M/reviews/recheck40-3-prompt.md ]; then cmp -s $M/reviews/recheck40-3-prompt.md $run/recheck40-3-prompt.md && echo "已在（相同）  reviews/recheck40-3-prompt.md"; else cp $run/recheck40-3-prompt.md $M/reviews/recheck40-3-prompt.md; echo "放入  reviews/recheck40-3-prompt.md"; fi
# 3) 文档
python3 $run/docs-r40f.py "$R" --write | tail -n 1
python3 $run/docs-r40f.py "$R" | tail -n 1
# 4) m30 重出；新自查的试验；再重出
python3 $run/mk30.py "$R" --write | tail -n 1
mkdir -p $run/tdd/guard-30.out
bash $run/guard-30.sh "$R" $run/tdd/guard-30.out 2>&1 | tee $run/tdd/guard-30.txt
grep -q '重复的键：响了' $run/tdd/guard-30.txt
grep -q 'sha256（在拷贝里把 reviews/recheck-2.md 换成第四个提交里那份，干跑 mk30.py）：响了' $run/tdd/guard-30.txt
python3 $run/mk30.py "$R" --write | tail -n 1
python3 /tmp/r32-run/mksums.py "$M" | tail -n 1
# 5) 暂存、守卫、清单、扫暂存行
git add -A
guards | tee $run/tdd/guard-26.txt
grep -q '^37 passed' $run/tdd/guard-26.txt
for d in m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m1-clean-install-2026-12-09; do
  (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0"
done
python3 "$E/m26-clone-source-2026-12-11/patches/scan-staged.py"
python3 $run/mk30.py "$R" | tail -n 1
git diff --cached --stat | tail -n 1
echo BUILD RESULT: PASS
