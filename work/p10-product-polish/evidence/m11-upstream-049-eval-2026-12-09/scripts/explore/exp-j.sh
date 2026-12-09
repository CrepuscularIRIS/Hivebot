set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
node $G $CDP eval - "(()=>{const b=[...document.querySelectorAll('button.bt-row')].find(e=>/Chief/.test(e.getAttribute('aria-label')||'')); if(!b) return 'rows: '+[...document.querySelectorAll('button.bt-row')].map(e=>e.getAttribute('aria-label')).join('|'); b.click(); return 'opened '+(b.getAttribute('aria-label'))})()" | cut -c1-160; sleep 2
echo '--- Chief 说过的话里带 toolset / paused 的句子'
node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(toolset|can't be resumed|cannot be resumed|no direct)[^\\n]*/g)||[]).slice(0,6).map(s=>s.slice(0,700)))" | cut -c1-2400
node $G $CDP shot - $S/e5-chief-chat.png >/dev/null 2>&1
echo '--- 退出'; $PROBE close; for i in $(seq 1 60); do a=$(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l); e=$(pgrep -u 1000 -f 'resources/app/src/host[.]mjs' | wc -l); [ "$a" = 0 ] && [ "$e" = 0 ] && break; sleep 1; done; sleep 2
echo "after-close: app=$a engines=$e lock=$(ls $H/.ds-bot/bot/state.lock 2>/dev/null | wc -l)"
X=$(head -n 1 $S/xvfb.pid 2>/dev/null); case "$X" in ''|*[!0-9]*) ;; *) [ "$(ps -o cmd= -p "$X" 2>/dev/null)" = 'Xvfb :95 -screen 0 1320x860x24' ] && python3 /home/lingxufeng/bot/scripts/bot-reap "$X" | tail -n 1;; esac
echo "xvfb95=$(pgrep -u 1000 -f '^Xvfb :95( |$)' | wc -l)"