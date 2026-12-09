set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
WK=$($PROBE ready 60000 | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
echo "worker=$WK busy=$($PROBE busy $WK) paused=$($PROBE paused-count)"
echo '--- 页面上有没有提到 paused / interrupted / resume 的可见文字（Chief 窗口刚打开时）'
node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(paused|Paused|interrupted|Interrupted|resume|Resume|stopped)[^\\n]*/g)||[]).slice(0,8))" | cut -c1-700
echo '--- 侧栏按钮'; node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('button[data-session-id],button[data-bot-id]')].map(e=>[e.getAttribute('data-session-id')||e.getAttribute('data-bot-id'),(e.innerText||'').replace(/\\n/g,' | ').slice(0,70),e.getAttribute('aria-label')||'',e.getAttribute('title')||'']))" | cut -c1-600
node $G $CDP click - 'TEAM_TOOLS' | cut -c1-160; sleep 2
node $G $CDP shot - $S/e2-worker-chat.png >/dev/null 2>&1
echo '--- TEAM_TOOLS 聊天页文字'; node $G $CDP text - 4000 | grep -v '^$' | tail -n 12 | cut -c1-200
echo '--- 聊天页里可见的按钮'; node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('button')].filter(e=>e.getClientRects().length).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim()).filter(Boolean).slice(0,40))" | cut -c1-700