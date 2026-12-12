#!/usr/bin/env bash
# m32 的来源清单核对（H-248）的变异实跑：拿 mk32.py 做一个改坏的副本——把来源清单里 docs-r42b.py 那一行拿掉（第六个提交犯的就是这个错：三个文件从清单里丢了，
# 页里和文件表里跟着没了，第七个提交加的核对拦不住）——干跑必须断言、而且断言信息里点到 docs-r42b.py；没改过的干跑必须通过。
# 只写自己的输出目录（/tmp/r42-run/src-check-run/），不碰入库的那一份；带 --freeze 才把结果拷到 /tmp/r42-run/src-check/out.txt。
# 用法：src-check.sh <检出> [--mk32 <要变异的 mk32.py，默认是检出里入库的那一份>] [--freeze]      （检出里 m32 的 patches/ 要是齐的）
set -u
R="$1"; MK=""; FREEZE=""
[ "$#" -ge 2 ] && [ "$2" = "--mk32" ] && MK="$3" && [ "$#" -ge 4 ] && [ "$4" = "--freeze" ] && FREEZE=1
[ "$#" -ge 2 ] && [ "$2" = "--freeze" ] && FREEZE=1
Q=/tmp/r42-run; OUT=$Q/src-check-run; rm -rf $OUT; mkdir -p $OUT/mut
M32=work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12
[ -n "$MK" ] || MK=$R/$M32/patches/mk32.py
[ -f "$MK" ] || { echo "找不到 mk32.py：$MK"; exit 2; }
cd "$R" || exit 2
{
echo "# 变异对象 $MK（sha256 前 16 位 $(sha256sum "$MK" | cut -c1-16)）；在 $R 上干跑；$(date '+%Y-%m-%d %H:%M:%S')。改法：拿掉来源清单里 docs-r42b.py 那一行。"
python3 "$MK" . > $OUT/plain.out 2>&1; rc=$?
echo "没改过的干跑：rc=$rc；$(tail -n 1 $OUT/plain.out)"
python3 - "$MK" "$OUT/mut/mk32.py" <<'PY'
import io, sys
src, dst = sys.argv[1], sys.argv[2]
ls = io.open(src, encoding="utf-8").read().split(chr(10))
k = [i for i, l in enumerate(ls) if '("patches/docs-r42b.py", Q + "docs-r42b.py")' in l]
assert len(k) == 1, k
del ls[k[0]]
io.open(dst, "w", encoding="utf-8").write(chr(10).join(ls))
PY
python3 $OUT/mut/mk32.py . > $OUT/mutant.out 2>&1; mrc=$?
hit=$(grep -c "docs-r42b.py" $OUT/mutant.out)
echo "改坏的干跑：rc=$mrc；断言信息里点到 docs-r42b.py $hit 处；$(grep -m1 'AssertionError' $OUT/mutant.out | cut -c1-140)"
if [ "$rc" = 0 ] && [ "$mrc" != 0 ] && [ "$hit" != 0 ]; then echo "结论：拦住了"; else echo "结论：没拦住"; fi
} > $OUT/out.txt 2>&1
cat $OUT/out.txt
[ "$(tail -n 1 $OUT/out.txt)" = "结论：拦住了" ] || exit 1
[ -n "$FREEZE" ] && mkdir -p $Q/src-check && cp $OUT/out.txt $Q/src-check/out.txt && echo "已拷到入库的那一份：$Q/src-check/out.txt"
exit 0
