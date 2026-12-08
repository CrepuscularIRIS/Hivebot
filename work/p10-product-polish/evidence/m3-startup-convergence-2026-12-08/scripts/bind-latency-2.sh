#!/usr/bin/env bash
# 场景二：插件初始化时 bot/ 目录还不存在（没启动过就装增强包的首启）。做法：在跑起来的环境里停引擎、删掉 bot/ 与插件状态，再启动并测。
set -u
export DSBOT_TRIAL=/tmp/bot-demo-047 REPO=/home/lingxufeng/bot
cd $REPO || exit 1
FRESH=$DSBOT_TRIAL/home-fresh
export REPO ENGINE_NODE=$DSBOT_TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node ENGINE_APP=$DSBOT_TRIAL/squashfs-root/resources/app ENGINE_URLF=$DSBOT_TRIAL/engine.url ENGINE_LOG=$DSBOT_TRIAL/host-fresh-r15.log
. scripts/lib/headless-engine.sh
for p in $(cat $DSBOT_TRIAL/engine.pids 2>/dev/null); do engine_stop $p; done; : > $DSBOT_TRIAL/engine.pids
rm -rf $FRESH/.ds-bot/bot $DSBOT_TRIAL/sa-state-fresh
[ -d $FRESH/.ds-bot/bot ] && echo "bot/ still there"
# bot/ 不存在时启动引擎：看 DS-Bot 何时创建它
ENGINE_PIDS=""
engine_start $FRESH
for i in $(seq 1 200); do [ -d $FRESH/.ds-bot/bot ] && { echo "bot/ created ${i}x50ms after engine_start"; break; }; sleep 0.05; done
engine_wait 30 || { echo "engine not up"; exit 1; }
echo "== first boot without bot/ at start =="
node /tmp/bot-demo-047/bind-latency.mjs $DSBOT_TRIAL/engine.url $FRESH; echo "rc=$?"
engine_stop_all
echo "engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
