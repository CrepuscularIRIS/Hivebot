#!/usr/bin/env bash
# 第 43 轮第二个文档提交（K-083 的证据页 m34）的核对：在干净检出里把六个文档退回 ae0bedae 的状态，重出 m34，按入库的顺序跑 docs-r43b.py（先严跑再干跑），
# 六个文档要和提交里的逐字节相同；再干跑全是「已有」；m34 重出一样；最后还原。输出目录里的 verify.out 一开始清空（其余文件当遍重写）。
# 用法：verify-r34.sh <检出> <输出目录>（要 /tmp/r43-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M34=$E/m34-k083-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
git checkout ae0bedae -- $DOCS
python3 $M34/patches/mk34.py . > "$O/mk34-first.out" 2>&1      # 只重出不入库：第一次干跑只要比对（m34 已经在提交里），目录和来源清单对得上才往下
step() { # step <脚本名> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M34/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（H-241）
}
step docs-r43b 严跑 "已写 6 个文件；已改 10、新加 6、已有 0"
step docs-r43b 干跑 "干跑 6 个文件；已改 0、新加 0、已有 16"
if git diff --quiet HEAD -- $DOCS; then echo "六个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "六个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
echo "mk34 重出（第一次，只比对）：$(tail -n 1 "$O/mk34-first.out")" | tee -a "$O/verify.out"
grep -qF "mk34 重出（第一次，只比对）：这一页和重出来的一样" "$O/verify.out" || ok=0
python3 $M34/patches/mk34.py . > "$O/mk34.out" 2>&1; rc=$?
echo "mk34 重出：rc=$rc；$(tail -n 1 "$O/mk34.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "mk34 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
