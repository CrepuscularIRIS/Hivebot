#!/usr/bin/env bash
# 第 42 轮文档脚本的核对：在干净检出里把五个文档退回 d4dee199 的状态，按入库的顺序跑 docs-r42a.py、docs-r42b.py、docs-r42c.py、docs-r42d.py、docs-r42e.py、docs-r42f.py（各先严跑再干跑），五个文档要和提交里的逐字节相同；
# 再干跑全是「已有」；mk32 重出一样；最后还原。输出目录里的 verify.out 一开始清空（其余文件当遍重写），每一步只看当遍的退出码和当遍那一行（H-235）。
# 用法：verify-r42.sh <检出> <输出目录>（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; cd "$R" || exit 2
ok=1
E=work/p10-product-polish/evidence; M32=$E/m32-post-merge-75-2026-12-12
DOCS="work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md"
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
: > "$O/verify.out"
git checkout d4dee199 -- $DOCS
step() { # step <脚本名> <严跑还是干跑> <这一行的期望>
  if [ "$2" = "严跑" ]; then A="--write --strict-first"; N="$1 --strict-first"; F="$1-strict.out"; else A=""; N="$1 再干跑"; F="$1-dry.out"; fi
  python3 $M32/patches/$1.py . $A > "$O/$F" 2>&1; rc=$?
  echo "$N：rc=$rc；$(tail -n 1 "$O/$F")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
  grep -qF "$N：rc=0；$3" "$O/line.txt" || ok=0      # 第 3 个参数才是期望的那一行（第四个提交里写成了 $2，整遍必然 FAIL，H-241）
}
step docs-r42a 严跑 "已写 4 个文件；已改 6、新加 8、已有 0"
step docs-r42a 干跑 "干跑 4 个文件；已改 0、新加 0、已有 13"
step docs-r42b 严跑 "已写 3 个文件；已改 5、新加 6、已有 0"
step docs-r42b 干跑 "干跑 3 个文件；已改 0、新加 0、已有 11"
step docs-r42c 严跑 "已写 2 个文件；已改 2、新加 2、已有 0"
step docs-r42c 干跑 "干跑 2 个文件；已改 0、新加 0、已有 4"
step docs-r42d 严跑 "已写 4 个文件；已改 3、新加 3、已有 0"
step docs-r42d 干跑 "干跑 4 个文件；已改 0、新加 0、已有 6"
step docs-r42e 严跑 "已写 3 个文件；已改 4、新加 2、已有 0"
step docs-r42e 干跑 "干跑 3 个文件；已改 0、新加 0、已有 7"
step docs-r42f 严跑 "已写 3 个文件；已改 5、新加 2、已有 0"
step docs-r42f 干跑 "干跑 3 个文件；已改 0、新加 0、已有 8"
if git diff --quiet HEAD -- $DOCS; then echo "五个文档和提交里的逐字节相同" | tee -a "$O/verify.out"; else echo "五个文档和提交里的不一样" | tee -a "$O/verify.out"; ok=0; fi
python3 $M32/patches/mk32.py . > "$O/mk32.out" 2>&1; rc=$?
echo "mk32 重出：rc=$rc；$(tail -n 1 "$O/mk32.out")" > "$O/line.txt"; cat "$O/line.txt" | tee -a "$O/verify.out"
grep -qF "mk32 重出：rc=0；这一页和重出来的一样" "$O/line.txt" || ok=0
git checkout HEAD -- $DOCS
if [ -z "$(git status --porcelain)" ]; then echo "检出还原干净" | tee -a "$O/verify.out"; else echo "检出没有还原干净" | tee -a "$O/verify.out"; ok=0; fi
if [ "$ok" = 1 ]; then echo "VERIFY RESULT: PASS"; else echo "VERIFY RESULT: FAIL"; fi
[ "$ok" = 1 ]
