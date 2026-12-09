set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); CH=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])'); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
echo "Chief 的完整回答："; node $G $CDP text - 9000 | grep -v '^$' | tail -n 4 | cut -c1-900
echo "work.paused 原文：$($PROBE eval 2>/dev/null || true)"
node $G $CDP eval - "(async () => { const r = await fetch('/api/bot', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({endpoint:'state', payload:{since:0}})}); const v = (await r.json()).value; return JSON.stringify({work: v.work, workerChat: (v.bots||[]).filter(b=>b.id!==v.mainBotIds[0]).map(b=>({id:b.id,name:b.name,latestTurn:b.latestTurn,preview:String(b.preview||'').slice(0,80)}))}).slice(0,1500) })()" | cut -c1-1700