#!/usr/bin/env bash
# 第 40 轮文档脚本的核对：在干净检出里把六个文档退回 c9c39f0e 的状态，挨着跑 docs-r40a、docs-r40c、docs-r40b、docs-r40d、docs-r40e、docs-r40f（都带 --strict-first），
# 结果要和提交里的六个文档逐字节相同（和 HEAD 比：checkout <旧提交> -- 之后暂存区里是旧版本，不能和暂存区比）；再干跑最后一个，应该全是「已有」。
# 用法：verify-r40.sh <检出> <输出目录>
set -u
W="$1"; O="$2"; mkdir -p "$O"; cd "$W" || exit 2
DOCS="work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md docs-public/RELEASE-NOTES.md"
E=work/p10-product-polish/evidence/m30-clone-failure-2026-12-12
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
ok=1
: > "$O/verify.out"
git checkout -q c9c39f0e -- $DOCS
python3 $E/patches/docs-r40a.py . --write --strict-first > "$O/a.out" 2>&1; echo "docs-r40a --strict-first：rc=$?；$(tail -n 1 "$O/a.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 6 个文件；已改 9、新加 4、已有 0' "$O/verify.out" || ok=0
python3 $E/patches/docs-r40c.py . --write --strict-first > "$O/c.out" 2>&1; echo "docs-r40c --strict-first：rc=$?；$(tail -n 1 "$O/c.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 6 个文件；已改 12、新加 1、已有 0' "$O/verify.out" || ok=0
python3 $E/patches/docs-r40b.py . --write --strict-first > "$O/b.out" 2>&1; echo "docs-r40b --strict-first：rc=$?；$(tail -n 1 "$O/b.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 4 个文件；已改 5、新加 2、已有 0' "$O/verify.out" || ok=0
python3 $E/patches/docs-r40d.py . --write --strict-first > "$O/d.out" 2>&1; echo "docs-r40d --strict-first：rc=$?；$(tail -n 1 "$O/d.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 5 个文件；已改 12、新加 2、已有 0' "$O/verify.out" || ok=0
python3 $E/patches/docs-r40e.py . --write --strict-first > "$O/e.out" 2>&1; echo "docs-r40e --strict-first：rc=$?；$(tail -n 1 "$O/e.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 2 个文件；已改 5、新加 2、已有 0' "$O/verify.out" || ok=0
python3 $E/patches/docs-r40f.py . --write --strict-first > "$O/f.out" 2>&1; echo "docs-r40f --strict-first：rc=$?；$(tail -n 1 "$O/f.out")" | tee -a "$O/verify.out"
grep -q 'rc=0；已写 3 个文件；已改 8、新加 2、已有 0' "$O/verify.out" || ok=0
if git diff --quiet HEAD -- $DOCS
then
  echo "六个文档和提交里的逐字节相同" | tee -a "$O/verify.out"
else
  echo "有文档不一样：$(git diff --stat HEAD -- $DOCS | tail -n 1)" | tee -a "$O/verify.out"; ok=0
fi
python3 $E/patches/docs-r40f.py . > "$O/f-dry.out" 2>&1; echo "docs-r40f 再干跑：rc=$?；$(tail -n 1 "$O/f-dry.out")" | tee -a "$O/verify.out"
grep -q 'docs-r40f 再干跑：rc=0；干跑 3 个文件；已改 0、新加 0、已有 11' "$O/verify.out" || ok=0
python3 $E/patches/mk30.py . > "$O/mk30.out" 2>&1; echo "m30 重出：rc=$?；$(tail -n 1 "$O/mk30.out")" | tee -a "$O/verify.out"
grep -q 'm30 重出：rc=0；这一页和重出来的一样' "$O/verify.out" || ok=0
git checkout -q HEAD -- $DOCS
[ -z "$(git status --porcelain)" ] && echo "检出还原干净" | tee -a "$O/verify.out"
if [ "$ok" = 1 ]
then
  echo "VERIFY RESULT: PASS" | tee -a "$O/verify.out"
else
  echo "VERIFY RESULT: FAIL" | tee -a "$O/verify.out"; exit 1
fi
