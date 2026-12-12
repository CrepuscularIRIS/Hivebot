#!/usr/bin/env bash
# 第 38 轮的第九遍：还是提交 T（a592d613）——第八遍的清单第 2 步不过（A4：Chief 在 180 秒内没把第一件活派出去，只调了几个查询工具），在最终提交上整套重来。
# 在它的干净检出上跑全量、model_check 和入库的清单整遍。变异记录沿用 d5ed77e4（87 项、开场判据、9 处、33 项、重做 2 项）和 e95721d1
# （第二轮 18 + 3 项、E01–E06）上的那两份——那些脚本和测试在 a92f74d1 上没变；K-082 的三条新测试对着改之前的函数是红的（tdd/red-14）。
# 用法：rerun-8.sh <干净检出>。去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-t2; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$REPO" /tmp/bot-r38t2-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$?（accept 自己的 rc：$(grep -o 'accept rc=[0-9]*' "$O/accept.driver" | tail -n 1)） $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
