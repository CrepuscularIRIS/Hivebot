set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); CH=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])'); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
echo '--- 侧栏里 TEAM_TOOLS 那一项的属性'
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('*')].filter(e=>e.children.length<6&&/^TEAM_TOOLS/.test((e.innerText||'').trim())&&(e.innerText||'').length<160).slice(-3).map(e=>({tag:e.tagName,attrs:[...e.attributes].map(a=>a.name+'='+a.value.slice(0,50)),len:(e.innerText||'').length})))" | cut -c1-900
node $G $CDP eval - "(()=>{const c=[...document.querySelectorAll('*')].filter(e=>/^TEAM_TOOLS/.test((e.innerText||'').trim())&&(e.innerText||'').length<160); const t=c[c.length-1]; if(!t) return 'none'; (t.closest('button')||t).click(); return 'clicked '+(t.closest('button')?'button':t.tagName)})()" | cut -c1-140; sleep 2
node $G $CDP shot - $S/e3-worker-own-chat.png >/dev/null 2>&1
echo '--- 现在打开的是'; node $G $CDP eval - "JSON.stringify({h1:[...document.querySelectorAll('h1,h2,[class*=title],[class*=header]')].map(e=>(e.innerText||'').trim().slice(0,40)).filter(Boolean).slice(0,8), composer:[...document.querySelectorAll('textarea,[contenteditable=true]')].map(e=>e.getAttribute('placeholder')||e.getAttribute('data-placeholder')||''), last:(document.body.innerText||'').trim().split(/\\n+/).slice(-14)})" | cut -c1-1500