set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
WK=$($PROBE ready 60000 | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
node $G $CDP eval - "(()=>{const b=document.querySelector('button[data-session-id=\"$WK\"]'); if(!b) return 'no sidebar button'; b.click(); return 'clicked sidebar'})()" | cut -c1-120; sleep 2
node $G $CDP shot - $S/e2-worker-chat.png >/dev/null 2>&1
echo '--- 页面标题与地址'; node $G $CDP pages | cut -c1-140
echo '--- TEAM_TOOLS 页文字（末尾 30 行）'; node $G $CDP text - 6000 | grep -v '^$' | tail -n 30 | cut -c1-220
echo '--- 页里提到 paused / interrupted / resume 的文字'; node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(paused|Paused|interrupted|Interrupted|resume|Resume|Retry|Continue)[^\\n]*/g)||[]).slice(0,10))" | cut -c1-900
echo '--- 可见按钮（去重）'; node $G $CDP eval - "JSON.stringify([...new Set([...document.querySelectorAll('button,[role=button]')].filter(e=>e.getClientRects().length).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,40)).filter(Boolean))].slice(0,60))" | cut -c1-900