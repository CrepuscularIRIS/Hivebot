#!/usr/bin/env bash
# 第 38 轮返修之后第二批的第三次（第一次在 8bbd5bc7 上，被测提交自己带着一条红的全量，停了；第二次在 e1de334c 上四段都跑完，
# 清单第 8 步被开场判据的假 FAIL 拦下——判据修掉是提交 fa85326b，所以第三遍在它的干净检出上整套重来）。
# 用法：rerun-3.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR（它们指向真实的数据目录，判据都用不着）。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-k; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-run/mutate-r38b.py "$REPO" "$O/mut-r38b.txt" > "$O/mut.log" 2>&1; echo "变异 rc=$? $(tail -n 1 "$O/mut-r38b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-a3.py "$REPO" > "$O/mut-a3.txt" 2>&1; echo "开场判据的变异 rc=$? $(tail -n 1 "$O/mut-a3.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38k-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/soak-b.sh "$REPO" /tmp/bot-r38k-soak "$O/soak" > "$O/soak.driver" 2>&1; echo "20 单元那一段 rc=$? $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
