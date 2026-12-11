#!/usr/bin/env bash
# 第 38 轮只读复核之后的第四遍：提交 L（b9abbf4e）只改了清单核对的一个匹配模式、库的一条分支和测试。这一遍跑：三批变异、全量、入库的清单整遍。
# 20 单元没有重跑（soak-20.sh、engine-pids.sh 没动；20 单元的数仍是第三遍 fa85326b 的）。
# 用法：rerun-4.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-l; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-run/mutate-r38b.py "$REPO" "$O/mut-r38b.txt" > "$O/mut.log" 2>&1; echo "变异 rc=$? $(tail -n 1 "$O/mut-r38b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-a3.py "$REPO" > "$O/mut-a3.txt" 2>&1; echo "开场判据的变异 rc=$? $(tail -n 1 "$O/mut-a3.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38c.py "$REPO" > "$O/mut-r38c.txt" 2>&1; echo "复核那几处的变异 rc=$? $(tail -n 1 "$O/mut-r38c.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38l-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$? $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
