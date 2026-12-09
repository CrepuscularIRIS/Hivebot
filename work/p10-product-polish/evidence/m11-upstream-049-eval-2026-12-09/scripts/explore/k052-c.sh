set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052
node $G $CDP click - 'Create new Bot' | cut -c1-120; sleep 2
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,ph:(e.getAttribute('placeholder')||'').slice(0,40),val:(e.value||e.innerText||'').slice(0,30),aria:e.getAttribute('aria-label')||'',focused:document.activeElement===e})))" | cut -c1-600
node $G $CDP type - 'focused' 'Probe-Bot' | cut -c1-100; sleep 0.5
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('button')].filter(e=>e.getClientRects().length).map(e=>[(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,24),e.disabled]).filter(b=>b[0]))" | cut -c1-500
node $G $CDP click - 'Create' | cut -c1-140; sleep 3
node $G $CDP shot - $S/01-after-create.png >/dev/null 2>&1
echo '--- Create 之后'; node $G $CDP eval - "JSON.stringify({inputs:[...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,ph:(e.getAttribute('placeholder')||'').slice(0,40),aria:(e.getAttribute('aria-label')||'').slice(0,30),len:(e.value||e.innerText||'').length,focused:document.activeElement===e})), buttons:[...new Set([...document.querySelectorAll('button,[role=button],[role=tab]')].filter(e=>e.getClientRects().length).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,26)).filter(Boolean))].slice(0,40)})" | cut -c1-1500