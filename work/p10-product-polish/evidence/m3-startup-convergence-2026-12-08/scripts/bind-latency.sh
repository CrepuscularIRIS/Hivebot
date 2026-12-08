#!/usr/bin/env bash
# 首启绑定延迟：fresh-boot --ui 起环境，再测 Chief 出现到插件绑上的时间；然后重启引擎再测一次。
set -u
export DSBOT_TRIAL=/tmp/bot-demo-047 REPO=/home/lingxufeng/bot
cd $REPO || exit 1
out=$(bash scripts/fresh-boot.sh --ui 2>&1); rc=$?
echo "$out" | grep -E 'A1.6|A1 FAIL|ui-mode: engine pid' | sed 's/ url=.*//'
[ $rc = 0 ] || { echo "fresh-boot --ui rc=$rc"; exit 1; }
PID=$(echo "$out" | grep -oP 'ui-mode: engine pid=\K[0-9]+')
FRESH=$DSBOT_TRIAL/home-fresh
echo "== first boot =="
node /tmp/bot-demo-047/bind-latency.mjs $DSBOT_TRIAL/engine.url $FRESH; echo "rc=$?"
echo "== restart =="
REPO=$REPO ENGINE_NODE=$DSBOT_TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node ENGINE_APP=$DSBOT_TRIAL/squashfs-root/resources/app ENGINE_URLF=$DSBOT_TRIAL/engine.url ENGINE_LOG=$DSBOT_TRIAL/host-fresh-r15.log
. scripts/lib/headless-engine.sh
kill -TERM $PID; for i in $(seq 1 20); do engine_alive $PID || break; sleep 1; done; engine_alive $PID && echo "old engine still alive"
ENGINE_PIDS=""
T0=$(date +%s%3N)
engine_start $FRESH
engine_wait 30 || { echo "engine not up"; exit 1; }
echo "engine up after $(( $(date +%s%3N) - T0 ))ms"
node /tmp/bot-demo-047/bind-latency.mjs $DSBOT_TRIAL/engine.url $FRESH; echo "rc=$?"
engine_stop_all
echo "engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
