#!/usr/bin/env bash
# 第 38 轮提交 B 上的两项重跑（作者），先后跑、不同时：先 20 单元，再入库的验收清单整遍（第 11、12 步克隆的是这个检出）。
# 用法：rerun-b.sh。检出 /tmp/bot-wt/r38m（mut-b.sh 建的，游离在提交 B 上，必须干净）。
set -u
R=/tmp/r38-run; O=$R/rerun; mkdir -p "$O"; REPO=/tmp/bot-wt/r38m
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD)"; } > "$O/driver.out"
bash "$R/soak-b.sh" "$REPO" /tmp/bot-r38-soak "$O/soak" > "$O/soak.driver" 2>&1; echo "20 单元那一段 rc=$? $(date +%T)" >> "$O/driver.out"
bash "$R/accept-run.sh" "$REPO" /tmp/bot-r38-accept > "$O/accept.driver" 2>&1; echo "清单那一段 rc=$? $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"; tail -n 2 "$O/accept.driver" | cut -c1-200
