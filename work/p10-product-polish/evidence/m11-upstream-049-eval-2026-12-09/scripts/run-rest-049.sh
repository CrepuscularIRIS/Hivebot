#!/usr/bin/env bash
# 0.4.9 评估的其余两项：主路径判据、故障注入（含断网）。顺序跑；输出都在 /tmp/r25/pos/。
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
export DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; E=$W/work/p10-product-polish/evidence; T=/tmp/dsbot-trial-049; O=/tmp/r25/pos
mkdir -p $O/mp-out $O/fi-shots
echo "mp start $(date +%T)" > $O/mp.txt
bash $E/m1-main-path-2026-12-09/scripts/main-path-walk.sh "$T" "$T/home-fresh" :96 9448 $O/mp-out >> $O/mp.txt 2>&1
echo "mp rc=$? end $(date +%T)" >> $O/mp.txt
echo "leftover after mp: apps=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l)" >> $O/mp.txt
sleep 3
rm -rf "$T/home-fi"; cp -a "$T/home-fresh" "$T/home-fi"; rm -f "$T/home-fi/.ds-bot/bot/state.lock"
echo "fi start $(date +%T)" > $O/fi.txt
bash "$W/scripts/dsbot-provision/provision.sh" "$T/home-fi" --app-dir "$T/squashfs-root" --base-url http://127.0.0.1:9450/v1 > $O/fi-provision.txt 2>&1
echo "provision(home-fi) rc=$?" >> $O/fi.txt
F3=1 DSBOT_KEYFILE=/home/lingxufeng/bot/app/ui/.env bash $E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh "$T" "$T/home-fi" :97 9449 9450 $O/fi-shots >> $O/fi.txt 2>&1
echo "fi rc=$? end $(date +%T)" >> $O/fi.txt
echo "leftover after fi: apps=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l) proxy9450=$(ss -ltnp 2>/dev/null | grep -c ':9450 ')" >> $O/fi.txt
tail -n 3 $O/mp.txt | cut -c1-200; tail -n 4 $O/fi.txt | cut -c1-200