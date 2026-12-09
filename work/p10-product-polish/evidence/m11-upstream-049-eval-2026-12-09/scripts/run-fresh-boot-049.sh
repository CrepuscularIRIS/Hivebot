#!/usr/bin/env bash
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
mkdir -p /tmp/r25
echo "start $(date +%T)" > /tmp/r25/fresh-049.txt
HIVEBOT_REPO=/tmp/bot-wt/r25 DSH_LITELLM_API_KEY="$KEY" DSBOT_TRIAL=/tmp/dsbot-trial-049 bash /tmp/bot-wt/r25/scripts/fresh-boot.sh >> /tmp/r25/fresh-049.txt 2>&1
echo "fresh rc=$? end $(date +%T)" >> /tmp/r25/fresh-049.txt
tail -n 4 /tmp/r25/fresh-049.txt | cut -c1-220