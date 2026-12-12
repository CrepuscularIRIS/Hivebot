#!/usr/bin/env bash
# 第 38 轮的第六遍：第二次只读复核（review-r38b，在 6e5d3d69 上：通过、必改 0、不阻塞 8）之后，判据脚本又改了两处出错时的说明并补了 5 条测试
# （27e718e3、d5ed77e4）。在它的干净检出上：以前各批变异原样重跑（作者的 87 项、开场判据 4 项、复核第一轮的 9 项和 33 项 + 重做 2 项、
# 复核第二轮的 18 + 3 项）、作者新的一批 E01–E06、全量、入库的清单整遍。20 单元没有重跑（它的脚本没动）。
# 用法：rerun-6.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-q; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-run/mutate-r38b.py "$REPO" "$O/mut-r38b.txt" > "$O/mut.log" 2>&1; echo "四批 87 项 rc=$? $(tail -n 1 "$O/mut-r38b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-a3.py "$REPO" > "$O/mut-a3.txt" 2>&1; echo "开场判据的变异 rc=$? $(tail -n 1 "$O/mut-a3.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38c.py "$REPO" > "$O/mut-r38c.txt" 2>&1; echo "复核第一轮那 9 处 rc=$? $(tail -n 1 "$O/mut-r38c.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-review2/mut-mine.py "$REPO" "$O/mut-mine.txt" > "$O/mut-mine.log" 2>&1; echo "复核者第一轮的 33 项 rc=$? $(grep '^# 合计' "$O/mut-mine.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38d.py "$REPO" > "$O/mut-mine-redo.txt" 2>&1; echo "跳过的两项重做 rc=$? $(tail -n 1 "$O/mut-mine-redo.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-review3/mut2.py "$REPO" "$O/mut2.txt" > "$O/mut2.log" 2>&1; echo "复核者第二轮 18 项 rc=$? $(grep '^# 合计' "$O/mut2.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-review3/mut2b.py "$REPO" "$O/mut2b.txt" > "$O/mut2b.log" 2>&1; echo "复核者第二轮补做 3 项 rc=$? $(grep '^# 合计' "$O/mut2b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38e.py "$REPO" > "$O/mut-r38e.txt" 2>&1; echo "作者的 E01–E06 rc=$? $(tail -n 1 "$O/mut-r38e.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38q-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$?（accept 自己的 rc：$(grep -o 'accept rc=[0-9]*' "$O/accept.driver" | tail -n 1)） $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
