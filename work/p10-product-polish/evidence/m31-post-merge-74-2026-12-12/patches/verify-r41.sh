#!/usr/bin/env bash
# 第 41 轮文档脚本的核对：在干净检出里把五个文档退回 51523a64 的状态，先跑 docs-r41a.py、再跑 docs-r41b.py（都带 --strict-first），五个文档要和提交里的逐字节相同；
# 再各干跑一遍全是「已有」；mk31 重出一样；最后还原。用法：verify-r41.sh <检出> <输出目录>（要 /tmp/r39-run、/tmp/r41-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M31=$E/m31-post-merge-74-2026-12-12
DOCS="work/LOG.md docs/product/AI-HALLUCINATION-LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
git checkout 51523a64 -- $DOCS
python3 $M31/patches/docs-r41a.py . --write --strict-first > "$O/a.out" 2>&1; echo "docs-r41a --strict-first：rc=$?；$(tail -n 1 "$O/a.out")" | tee "$O/verify.out"
grep -q 'rc=0；已写 5 个文件；已改 9、新加 8、已有 0' "$O/verify.out" || ok=0
python3 $M31/patches/docs-r41b.py . --write --strict-first > "$O/b.out" 2>&1; echo "docs-r41b --strict-first：rc=$?；$(tail -n 1 "$O/b.out")" | tee -a "$O/verify.out"
grep -q 'docs-r41b --strict-first：rc=0；已写 4 个文件；已改 8、新加 3、已有 0' "$O/verify.out" || ok=0
if git diff --quiet HEAD -- $DOCS; then echo "五个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "五个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
python3 $M31/patches/docs-r41a.py . > "$O/a-dry.out" 2>&1; echo "docs-r41a 再干跑：rc=$?；$(tail -n 1 "$O/a-dry.out")" | tee -a "$O/verify.out"
grep -q 'docs-r41a 再干跑：rc=0；干跑 5 个文件；已改 0、新加 0、已有 23' "$O/verify.out" || ok=0
python3 $M31/patches/docs-r41b.py . > "$O/b-dry.out" 2>&1; echo "docs-r41b 再干跑：rc=$?；$(tail -n 1 "$O/b-dry.out")" | tee -a "$O/verify.out"
grep -q 'docs-r41b 再干跑：rc=0；干跑 4 个文件；已改 0、新加 0、已有 11' "$O/verify.out" || ok=0
python3 $M31/patches/mk31.py . > "$O/mk31.out" 2>&1; echo "mk31 重出：rc=$?；$(tail -n 1 "$O/mk31.out")" | tee -a "$O/verify.out"
grep -q 'mk31 重出：rc=0；这一页和重出来的一样' "$O/verify.out" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
