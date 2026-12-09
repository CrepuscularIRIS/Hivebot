set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
echo "侧栏项："; node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('[class*=bt-row-title]')].map(e=>{const c=e.closest('button,[role=button],[data-session-id],[data-bot-id],a'); return [e.innerText, c?c.tagName:null, c?[...c.attributes].map(a=>a.name+'='+a.value.slice(0,44)).join(' '):'（没有可点的祖先）', c?getComputedStyle(c).cursor:'']}))" | cut -c1-900
echo "B: 直接给 TEAM_TOOLS 的会话发一句话（paused=$($PROBE paused-count)，worker turn=$($PROBE activity $WK)）"
$PROBE send "$WK" "Status check: is work #W3 (sleep 45, then the crash file) still pending on your side? Answer in one sentence and do not run anything yet." | cut -c1-80
T0=$(date +%s); for i in $(seq 1 20); do sleep 2; n=$($PROBE paused-count); [ "$n" = 0 ] && echo "B: 第 $(( $(date +%s) - T0 )) 秒 paused 变 0" && break; done
echo "B 之后: paused=$($PROBE paused-count) 文件=$(ls $WS/crash-1796845514.txt 2>/dev/null | wc -l)"
node $G $CDP eval - "(async () => { const r = await fetch('/api/bot', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({endpoint:'state', payload:{since:0}})}); const v = (await r.json()).value; return JSON.stringify({paused:(v.work.paused||[]).map(p=>[p.ref,p.reason,p.kind]), workerPreview:String(((v.bots||[]).find(b=>b.id==='$WK')||{}).preview||'').slice(0,300), turns:(v.exchangeTurns||{})['$WK']}).slice(0,900) })()" | cut -c1-1000