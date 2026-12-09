#!/usr/bin/env bash
# K-052：0.4.9 上建成员时「Profile updated」提示条还出不出来、出多久
set -u
cd /home/lingxufeng/bot
KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY=(.*)$',open('app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())")
export DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs; MP=$W/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs
T=/tmp/dsbot-trial-049; H=$T/home-fresh; CDP=9447; S=/tmp/r25/k052; rm -rf $S; mkdir -p $S
echo "apps before: $(pgrep -u 1000 -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l)"
XVFB_PIDFILE=$S/xvfb.pid bash $P/gui-up.sh "$T" "$H" :95 $CDP $S/gui.log > $S/gui-up.out 2>&1; echo "gui-up rc=$?"
node $P/crash-probe.mjs $CDP dismiss
node $G $CDP eval - "(()=>{const b=[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&/^New/.test((e.innerText||'').trim())); if(!b) return 'no New'; b.click(); return 'clicked '+(b.innerText||'').trim()})()" | cut -c1-120; sleep 1
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('button,[role=menuitem]')].filter(e=>e.getClientRects().length).map(e=>(e.innerText||'').trim()).filter(t=>t&&t.length<30).slice(0,25))" | cut -c1-500
node $G $CDP click - 'Create new Bot' | cut -c1-140; sleep 2
node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,ph:e.getAttribute('placeholder')||'',val:(e.value||e.innerText||'').slice(0,30),aria:e.getAttribute('aria-label')||''})))" | cut -c1-600
node $G $CDP type - 'focused' 'Probe-Bot' | cut -c1-120
node $G $CDP click - 'Create' | cut -c1-140; sleep 3
node $G $CDP shot - $S/01-after-create.png >/dev/null 2>&1
echo '--- Create 之后的输入框'; node $G $CDP eval - "JSON.stringify([...document.querySelectorAll('input,textarea,[contenteditable=true]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,ph:(e.getAttribute('placeholder')||'').slice(0,40),aria:e.getAttribute('aria-label')||'',len:(e.value||e.innerText||'').length})))" | cut -c1-700
echo '--- 可见按钮'; node $G $CDP eval - "JSON.stringify([...new Set([...document.querySelectorAll('button,[role=button]')].filter(e=>e.getClientRects().length).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,30)).filter(Boolean))])" | cut -c1-800