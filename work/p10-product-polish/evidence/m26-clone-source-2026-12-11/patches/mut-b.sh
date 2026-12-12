#!/usr/bin/env bash
# 第 38 轮提交 B 上的变异检查 + 全量 + model_check。用法：mut-b.sh <检出>
set -u
R=/tmp/r38-run/mut-b; mkdir -p "$R"
cd /tmp/bot-wt/r38 || exit 2
git fetch -q origin 2>/dev/null || true
git worktree add --detach /tmp/bot-wt/r38m "$(cat /tmp/r38-run/sha-b.txt)" > "$R/wt.out" 2>&1 || { echo "建检出失败"; exit 2; }
echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg)" > "$R/driver.out"
python3 /tmp/r38-run/mutate-r38.py /tmp/bot-wt/r38m "$R/mut-r38.txt" > "$R/mut.log" 2>&1; echo "mutate rc=$? $(date +%T)" >> "$R/driver.out"
tail -n 1 "$R/mut-r38.txt" >> "$R/driver.out"
bash /tmp/r37-run/run-g.sh /tmp/bot-wt/r38m "$R" >> "$R/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$R/driver.out"
cat "$R/driver.out"
