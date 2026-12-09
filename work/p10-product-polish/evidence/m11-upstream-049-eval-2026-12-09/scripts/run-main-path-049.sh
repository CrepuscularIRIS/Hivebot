#!/usr/bin/env bash
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
W=/tmp/bot-wt/r25; T=/tmp/dsbot-trial-049; O=/tmp/r25/pos; rm -rf $O/mp-out-3; mkdir -p $O/mp-out-3
echo "mp3 start $(date +%T)" > $O/mp3.txt
HIVEBOT_REPO=$W DSH_LITELLM_API_KEY="$KEY" BOT=Recorder-B MARKER=classroom-B.txt EXPECT=HIVEBOT-B-OK bash $W/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh "$T" "$T/home-fresh" :96 9448 $O/mp-out-3 >> $O/mp3.txt 2>&1
echo "mp3 rc=$? end $(date +%T)" >> $O/mp3.txt
echo "leftover: apps=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l)" >> $O/mp3.txt
tail -n 6 $O/mp3.txt | cut -c1-220