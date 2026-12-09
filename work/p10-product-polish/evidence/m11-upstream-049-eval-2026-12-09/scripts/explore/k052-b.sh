set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/k052
node $G $CDP eval - "(()=>{const t=document.querySelector('textarea[aria-label=\"Message Chief\"]'); if(t&&!t.value){ } return JSON.stringify([...document.querySelectorAll('textarea')].map(e=>e.value.slice(0,40)))})()" | cut -c1-200
node $G $CDP key - 'Control+a' >/dev/null 2>&1; node $G $CDP key - 'Backspace' >/dev/null 2>&1
node $G $CDP eval - "(()=>{const t=document.querySelector('textarea[aria-label-label]') ; return JSON.stringify([...document.querySelectorAll('textarea')].map(e=>[e.getAttribute('aria-label'),e.value]))})()" | cut -c1-200
node $G $CDP click - 'New…' | cut -c1-140; sleep 1
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('[role=menuitem],[role=menu] *,[role=dialog] *,[data-radix-popper-content-wrapper] *')].filter(e=>e.children.length===0&&e.getClientRects().length).map(e=>(e.innerText||'').trim()).filter(Boolean).slice(0,20))" | cut -c1-500