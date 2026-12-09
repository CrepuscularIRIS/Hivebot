#!/usr/bin/env bash
# 0.4.9 上「委派被暂停」这个形态的界面长什么样、怎么恢复——探索脚本（不入库）
set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
T=/tmp/dsbot-trial-049; H=$T/home-fresh; CDP=9447; S=/tmp/r25/exp; mkdir -p $S
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
export DSH_LITELLM_API_KEY="$KEY"
echo "apps before: $(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines: $(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l) paused-file: $(ls $H/.ds-bot/bot/workspace/crash-*.txt 2>/dev/null | wc -l)"
XVFB_PIDFILE=$S/xvfb.pid bash $P/gui-up.sh "$T" "$H" :95 $CDP $S/gui.log > $S/gui-up.out 2>&1; echo "gui-up rc=$?"; tail -n 2 $S/gui-up.out
$PROBE dismiss
echo "ready: $($PROBE ready 60000)"
echo "paused-count: $($PROBE paused-count)"
echo "orch: $($PROBE orch)"
sleep 2; node $G $CDP shot - $S/e1-start-chief.png >/dev/null 2>&1
node $G $CDP text - 3000 | grep -v '^$' | tail -n 8 | cut -c1-160