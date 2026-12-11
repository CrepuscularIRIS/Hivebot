#!/usr/bin/env bash
# 第 38 轮返修之后（第二批；第一次在被测提交自己带着一条红的全量时起的，停掉了，见证据页）：在干净检出上依次跑变异、全量、入库的验收清单整遍（第 11、12 步走默认：clone 这个检出）、20 单元。一件跑完再起下一件。
# 用法：rerun-2.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR（它们指向真实的数据目录，判据都用不着）。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-i; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-run/mutate-r38b.py "$REPO" "$O/mut-r38b.txt" > "$O/mut.log" 2>&1; echo "变异 rc=$? $(tail -n 1 "$O/mut-r38b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38i-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/soak-b.sh "$REPO" /tmp/bot-r38i-soak "$O/soak" > "$O/soak.driver" 2>&1; echo "20 单元那一段 rc=$? $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
