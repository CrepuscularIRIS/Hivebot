#!/usr/bin/env bash
# 来源清单核对（H-248 那一种）的变异实跑：拿入库脚本给的 mk 脚本做一个改坏的副本——把来源清单里第一个 patches/ 条目拿掉（第六个提交犯的就是这种错：
# 三个文件从清单里丢了，页里和文件表里跟着没了，从来源清单自己比自己的那种核对拦不住）——干跑必须断言、而且断言信息是「目录里有、来源清单里没有的文件」；没改过的干跑必须通过。
# 只写自己的输出目录（/tmp/r43-run/src-check-run/），不碰入库的那一份；带 --freeze 才把结果拷到 /tmp/r43-run/src-check/out.txt。
# 用法：src-check.sh <检出> <mk 脚本的路径（检出里入库的那一份，或入库脚本指定的）> [--freeze]
set -u
R="$1"; MK="$2"; FREEZE="${3:-}"      # set -u 下不传第三个参数不能直接写 $3
Q=/tmp/r43-run; OUT=$Q/src-check-run; rm -rf $OUT; mkdir -p $OUT/mut
[ -f "$MK" ] || { echo "找不到 mk 脚本：$MK"; exit 2; }
cd "$R" || exit 2
{
echo "# 变异对象 $MK（sha256 前 16 位 $(sha256sum "$MK" | cut -c1-16)）；在 $R 上干跑；$(date '+%Y-%m-%d %H:%M:%S')。改法：拿掉来源清单里第一个 patches/ 条目所在的整行。"
python3 "$MK" . > $OUT/plain.out 2>&1; rc=$?
echo "没改过的干跑：rc=$rc；$(tail -n 1 $OUT/plain.out | cut -c1-90)"
MUT="$OUT/mut/$(basename "$MK" .py)/$(basename "$MK")"; mkdir -p "$(dirname "$MUT")"; python3 - "$MK" "$MUT" <<'PY'      # 副本要和原脚本同名（mk 脚本起跑时核对自己的用法行）
import io, re, sys
src, dst = sys.argv[1], sys.argv[2]
ls = io.open(src, encoding="utf-8").read().split(chr(10))
k = [i for i, l in enumerate(ls) if '("patches/' in l]
assert k, "来源清单里没有 patches/ 条目"
m = re.search(r'\("patches/[^"]+", [^)]*\), ?', ls[k[0]])
assert m, ls[k[0]]
gone = m.group(0)
ls[k[0]] = ls[k[0]][:m.start()] + ls[k[0]][m.end():]
io.open(dst, "w", encoding="utf-8").write(chr(10).join(ls))
print("拿掉的条目：" + re.search(r'"(patches/[^"]+)"', gone).group(1))
PY
python3 "$MUT" . > $OUT/mutant.out 2>&1; mrc=$?
hit=$(grep -c "来源清单里没有的文件" $OUT/mutant.out)
echo "改坏的干跑：rc=$mrc；断言信息是「目录里有、来源清单里没有的文件」$hit 处；$(grep -m1 'AssertionError' $OUT/mutant.out | cut -c1-150)"
if [ "$rc" = 0 ] && [ "$mrc" != 0 ] && [ "$hit" != 0 ]; then echo "结论：拦住了"; else echo "结论：没拦住"; fi
} > $OUT/out.txt 2>&1
cat $OUT/out.txt
[ "$(tail -n 1 $OUT/out.txt)" = "结论：拦住了" ] || exit 1
[ "$FREEZE" = "--freeze" ] && mkdir -p $Q/src-check && cp $OUT/out.txt $Q/src-check/out.txt && echo "已拷到入库的那一份：$Q/src-check/out.txt"
exit 0
