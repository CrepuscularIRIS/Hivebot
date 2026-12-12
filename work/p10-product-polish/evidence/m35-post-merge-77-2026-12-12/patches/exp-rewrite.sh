#!/usr/bin/env bash
# 实测：正在跑的 bash 脚本被改了之后会怎样。第一遍合并后回测的驱动在清单跑着的时候被原地重写（14:27:57），收尾读乱了三行（幻觉日志 H-267）；
# 这个脚本把两种改法各做一遍，在一个临时目录里做，不动别的文件。
# 用法：exp-rewrite.sh <输出文件>
set -u
O="$1"; D=$(mktemp -d /tmp/exp-rewrite.XXXXXX); cd "$D"
mk() { printf '%s\n' '#!/usr/bin/env bash' '# 头二' 'echo "起跑 $(date +%T)"' 'sleep 2' 'echo "verify-A rc=$?"' 'echo "收尾"' > "$1"; }
longer() { python3 - "$1" <<'EOF'
import io, sys
p = sys.argv[1]; s = io.open(p, encoding="utf-8").read()
s = s.replace("# 头二", "# 头二\n# 新加的一行，让后面的内容整体往后挪\n# 又一行").replace("verify-A", "verify-B")
io.open(p, "w", encoding="utf-8").write(s)
EOF
}
{
echo "# 实测 $(date '+%F %T')：正在跑的 bash 脚本被改了之后会怎样。"
echo '# 原脚本 6 行：第 3 行打印「起跑」、第 4 行 sleep 2、第 5 行 echo "verify-A rc=$?"、第 6 行打印「收尾」。'
echo "# 改法（两种情形一样）：在头里加两行、把 verify-A 换成 verify-B；都趁第 4 行 sleep 的时候改。"
mk t1.sh; I1=$(stat -c %i t1.sh)
bash t1.sh > out1.txt 2>&1 & P1=$!
sleep 0.5; longer t1.sh; I1b=$(stat -c %i t1.sh)
wait $P1; RC1=$?
echo "## 情形一：原地进行重写（Python 的 open(..., \"w\") 写回同一个文件；inode 改前 $I1、改后 $I1b）；脚本自己的退出码 $RC1"
cat out1.txt
mk t2.sh; I2=$(stat -c %i t2.sh)
bash t2.sh > out2.txt 2>&1 & P2=$!
sleep 0.5; mk t2.new; longer t2.new; mv t2.new t2.sh; I2b=$(stat -c %i t2.sh)
wait $P2; RC2=$?
echo "## 情形二：换文件（写好 t2.new 再 mv 盖上来；inode 改前 $I2、改后 $I2b）；脚本自己的退出码 $RC2"
cat out2.txt
echo "# 读法：情形一里 sleep 之后 bash 从错的位置读——先执行到半截的一句（command not found），又把新文件里从「起跑」那一行起的几行执行了一遍（打印的 verify-B 是新文件的内容）；情形二不受影响（打印的 verify-A 是旧文件的内容）。"
} > "$O" 2>&1
cd /; rm -rf "$D"
cat "$O"
