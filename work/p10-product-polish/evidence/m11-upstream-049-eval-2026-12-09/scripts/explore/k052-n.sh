set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
CDP=9447; S=/tmp/r25/k052
node $G $CDP shot - $S/05-after-first-message.png >/dev/null 2>&1
echo '--- 探测到 Profile updated 的时间线（发消息后每 0.5 秒记一次第一次出现）'
node $G $CDP text - 5000 | grep -v '^$' | tail -n 12 | cut -c1-160
echo '--- 退出'
node $P/crash-probe.mjs $CDP close >/dev/null 2>&1 || true
for i in $(seq 1 60); do a=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l); e=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l); [ "$a" = 0 ] && [ "$e" = 0 ] && break; sleep 1; done; sleep 2
echo "after-close: app=$a engines=$e"
X=$(head -n 1 $S/xvfb.pid 2>/dev/null); case "$X" in ''|*[!0-9]*) ;; *) [ "$(ps -o cmd= -p "$X" 2>/dev/null)" = 'Xvfb :95 -screen 0 1320x860x24' ] && python3 /home/lingxufeng/bot/scripts/bot-reap "$X" | tail -n 1;; esac
echo "xvfb95=$(pgrep -u 1000 -f '^Xvfb :95( |$)' | wc -l)"