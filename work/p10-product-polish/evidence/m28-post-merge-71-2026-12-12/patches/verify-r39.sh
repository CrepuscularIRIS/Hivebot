#!/usr/bin/env bash
# 核对 docs-r39a.py 和 docs-r39b.py（第 39 轮第一笔、第二笔改文档的两个脚本，后一个接在前一个后面跑）。
# 四条路：八个文档分别是 9cc786c8 / 53a39d86 / 69bdfc30 / d70740c8 的状态时各跑一遍（两个脚本都 --write），产物必须逐字节相同；
# 从 d70740c8（改动之前最远的状态）那一条两个脚本都带 --strict-first，第一遍不许出现「已有」；
# 跑完把 docs-r39b.py 再干跑一遍（六个文件都要「内容没变」）、再带 --strict-first 干跑一遍（应停在第一处「已有」，rc=1）。
# docs-r39a.py 的干跑这里不再做：它核对的是 work/LOG.md 第 39 轮小节末尾九行，接上第二拨四段之后那一段就不再是末尾。
# 用法：verify-r39.sh <检出> <输出目录>
#   检出里要带着这两个轮次的新文件（m27 的 reviews/recheck-12.md、recheck12-prompt.md，m28 整个目录），提交没提交都行。
#   它会把那八个文档换成旧版本再跑；跑完工作区里留的是产物（和最后提交的版本相同），之后要重新 git add。
#   m27 干净的 README 每次都用库里的东西重出（mk27readme2.py 固定写到 /tmp/r38-run/m27-README.md，这里再拷一份）。
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
M26=work/p10-product-polish/evidence/m26-clone-source-2026-12-11
M27=work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11
M28=work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12
DOCS="$M26/README.md $M27/README.md work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs-public/RELEASE-NOTES.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md"
rc=0
M27_DIR="$R/$M27" M27_SHOTS="$(cat $M27/patches/shots-m27.txt)" python3 $M27/patches/mk27readme2.py "$R" 5b536066 p10-r38-log > "$O/m27-clean.out" 2>&1 || { echo "mk27readme2.py rc=$?"; rc=1; }
cp /tmp/r38-run/m27-README.md "$O/m27-clean.md"
echo "m27 干净的 README：$(wc -l < "$O/m27-clean.md") 行，$(cat "$O/m27-clean.out")"
for S in 9cc786c8 53a39d86 69bdfc30 d70740c8; do
  git checkout -q $S -- $DOCS || { echo "checkout $S 失败"; exit 2; }
  EXTRA=""
  if [ "$S" = d70740c8 ]; then EXTRA="--strict-first"; fi
  M27_CLEAN="$O/m27-clean.md" python3 $M28/patches/docs-r39a.py "$R" --write $EXTRA > "$O/from-$S-a.out" 2>&1; x=$?
  echo "从 $S 的文档状态 docs-r39a.py --write $EXTRA：rc=$x；$(tail -n 1 "$O/from-$S-a.out")"
  [ $x = 0 ] || { rc=1; tail -n 6 "$O/from-$S-a.out"; }
  python3 $M28/patches/docs-r39b.py "$R" --write $EXTRA > "$O/from-$S-b.out" 2>&1; x=$?
  echo "从 $S 的文档状态 docs-r39b.py --write $EXTRA：rc=$x；$(tail -n 1 "$O/from-$S-b.out")"
  [ $x = 0 ] || { rc=1; tail -n 6 "$O/from-$S-b.out"; }
  for f in $DOCS; do mkdir -p "$O/from-$S/$(dirname $f)"; cp "$f" "$O/from-$S/$f"; done
done
for S in 53a39d86 69bdfc30 d70740c8; do
  if diff -r "$O/from-9cc786c8" "$O/from-$S" > "$O/diff-9cc786c8-$S.txt"; then echo "和从 9cc786c8 状态跑出来的逐字节相同：$S"; else echo "不同：$S"; rc=1; fi
done
python3 $M28/patches/docs-r39b.py "$R" > "$O/dry-again.out" 2>&1; x=$?
echo "docs-r39b.py 再干跑一遍：rc=$x；$(tail -n 1 "$O/dry-again.out")；内容没变的文件 $(grep -c '内容没变' "$O/dry-again.out") 个"
{ [ $x = 0 ] && [ "$(grep -c '内容没变' "$O/dry-again.out")" = 6 ]; } || rc=1
python3 $M28/patches/docs-r39b.py "$R" --strict-first > "$O/dry-strict-again.out" 2>&1; x=$?
echo "改完之后再带 --strict-first 干跑：rc=$x（应为 1，停在第一处「已有」）"
[ $x = 1 ] || rc=1
python3 $M28/patches/mk28.py "$R" > "$O/m28-check.out" 2>&1; x=$?
echo "m28 这一页逐字节重出：rc=$x；$(tail -n 1 "$O/m28-check.out")"
[ $x = 0 ] || rc=1
(cd "$O/from-9cc786c8" && find . -type f | sort | xargs sha256sum) > "$O/final-sha256.txt"
cat "$O/final-sha256.txt"
echo "VERIFY RESULT: $([ $rc = 0 ] && echo PASS || echo FAIL)"
exit $rc
