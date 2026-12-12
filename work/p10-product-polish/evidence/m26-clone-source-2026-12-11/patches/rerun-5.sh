#!/usr/bin/env bash
# 第 38 轮的第五遍：第四遍（提交 L，b9abbf4e）的清单第 5 步不过（K-081：第 2 步停引擎太早，留下一件没做完的委派和一个没回答的提问），
# 提交 N（c246752e）改了第 2 步的判据和探针之后整套重来：三批变异、全量、入库的清单整遍。20 单元没有重跑（它的脚本没动）。
# 用法：rerun-5.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-n; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-run/mutate-r38b.py "$REPO" "$O/mut-r38b.txt" > "$O/mut.log" 2>&1; echo "变异 rc=$? $(tail -n 1 "$O/mut-r38b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-a3.py "$REPO" > "$O/mut-a3.txt" 2>&1; echo "开场判据的变异 rc=$? $(tail -n 1 "$O/mut-a3.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38c.py "$REPO" > "$O/mut-r38c.txt" 2>&1; echo "复核那几处的变异 rc=$? $(tail -n 1 "$O/mut-r38c.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38n-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$?（accept 自己的 rc：$(grep -o 'accept rc=[0-9]*' "$O/accept.driver" | tail -n 1)） $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
