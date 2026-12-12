#!/usr/bin/env bash
# 第 41 轮文档脚本的核对：在干净检出里把五个文档退回 51523a64 的状态，按入库的顺序跑 docs-r41a.py、docs-r41b.py、docs-r41c.py、docs-r41d.py——
# 每一个先严跑（--strict-first）再干跑（干跑必须全是「已有」；后一个脚本是在前一个的输出上跑的），五个文档要和提交里的逐字节相同；
# mk31 重出一样；最后还原。
# 改正过两处：头一版把 docs-r41a 的干跑排在 docs-r41b 写入之后，必然 FAIL（第四个提交）；输出目录沿用上一遍时 mk31 那一步会误报 PASS（第五个提交：
# 一开始清空 verify.out，每一步只看当遍的退出码和当遍那一行）。
# 用法：verify-r41.sh <检出> <输出目录>（要 /tmp/r39-run、/tmp/r41-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M31=$E/m31-post-merge-74-2026-12-12
DOCS="work/LOG.md docs/product/AI-HALLUCINATION-LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"     # 输出目录沿用上一遍也不受影响（H-235）
git checkout 51523a64 -- $DOCS
step() { # step <脚本名> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M31/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0
}
step docs-r41a 严跑 "已写 5 个文件；已改 9、新加 8、已有 0"
step docs-r41a 干跑 "干跑 5 个文件；已改 0、新加 0、已有 23"
step docs-r41b 严跑 "已写 4 个文件；已改 8、新加 3、已有 0"
step docs-r41b 干跑 "干跑 4 个文件；已改 0、新加 0、已有 11"
step docs-r41c 严跑 "已写 1 个文件；已改 0、新加 1、已有 0"
step docs-r41c 干跑 "干跑 1 个文件；已改 0、新加 0、已有 1"
step docs-r41d 严跑 "已写 4 个文件；已改 6、新加 4、已有 0"
step docs-r41d 干跑 "干跑 4 个文件；已改 0、新加 0、已有 10"
if git diff --quiet HEAD -- $DOCS; then echo "五个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "五个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
python3 $M31/patches/mk31.py . > "$O/mk31.out" 2>&1; rc=$?
echo "mk31 重出：rc=$rc；$(tail -n 1 "$O/mk31.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "mk31 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
