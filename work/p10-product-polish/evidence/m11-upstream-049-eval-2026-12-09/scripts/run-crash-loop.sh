#!/usr/bin/env bash
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
O=/tmp/r25/pos/crash-loop.txt; : > "$O"
for i in 2 3 4; do
  mkdir -p /tmp/r25/pos/crash-shots-$i
  echo "=== run $i start $(date +%T)" >> "$O"
  HIVEBOT_REPO=/tmp/bot-wt/r25 DSH_LITELLM_API_KEY="$KEY" bash /tmp/bot-wt/r25/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh /tmp/dsbot-trial-049 /tmp/dsbot-trial-049/home-fresh :95 9447 /tmp/r25/pos/crash-shots-$i > /tmp/r25/pos/crash-run$i.txt 2>&1
  rc=$?
  echo "run $i rc=$rc | $(grep -E 'C3 ' /tmp/r25/pos/crash-run$i.txt | head -n 1 | cut -c1-150) | $(tail -n 1 /tmp/r25/pos/crash-run$i.txt | cut -c1-60)" >> "$O"
  echo "leftover: apps=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l) xvfb95=$(pgrep -u 1000 -f '^Xvfb :95( |$)' | wc -l)" >> "$O"
  grep -q '"form":"paused"' /tmp/r25/pos/crash-run$i.txt && break
done
echo "end $(date +%T)" >> "$O"