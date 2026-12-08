#!/usr/bin/env bash
# K-012 判据：机器上同时有两个数据目录的引擎时，health-check 的 [1/4 引擎] 只数自己那个。
set -u
REPO="${HIVEBOT_REPO:-/home/lingxufeng/bot}"
T="${1:?用法: health-check-two-engines.sh <试验目录> <旧版 health-check.sh>}"; OLD="$2"
RT=$T/squashfs-root/resources/primary-runtime/dependencies/node/bin/node
APP=$T/squashfs-root/resources/app
export DSH_LITELLM_API_KEY="$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$REPO/app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))")"
mkdir -p "$T" && A="$(mktemp -d "$T/k012-a.XXXXXX")" && B="$(mktemp -d "$T/k012-b.XXXXXX")"
ENGINE_NODE=$RT ENGINE_APP=$APP ENGINE_URLF=$A/engine.url ENGINE_LOG=$A/engine.log
. $REPO/scripts/lib/headless-engine.sh
engine_start "${3:-$T/home-fresh}"
engine_wait 30 || { echo "engine A not ready"; tail -n 5 $A/engine.log; exit 1; }
ENGINE_URLF=$B/engine.url ENGINE_LOG=$B/engine.log
engine_start "${4:-$T/home-stale-fixed}"
engine_wait 30 || { echo "engine B not ready"; exit 1; }
echo "engines on machine: $(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
for i in 1 2; do
  if [ $i = 1 ]; then HC=$REPO/scripts/health-check.sh; else HC="$OLD"; fi
  OUT=$(DSBOT_TRIAL=$A bash $HC 2>&1); rc=$?
  echo "--- $HC rc=$rc"; printf '%s\n' "$OUT" | grep -E '^\[1/4|^RESULT' 
done
for p in $ENGINE_PIDS; do engine_stop $p; done
left=0; for p in $ENGINE_PIDS; do engine_alive "$p" && left=$((left+1)); done; echo "test engines still alive after stop: $left" # 机器上别的引擎（别的试验在跑）不算
rm -rf "$A" "$B"
