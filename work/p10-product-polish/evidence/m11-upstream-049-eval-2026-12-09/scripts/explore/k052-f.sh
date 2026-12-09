set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052; H=/tmp/dsbot-trial-049/home-fresh
state() { node $G $CDP eval - "(async () => { const r = await fetch('/api/bot', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({endpoint:'state', payload:{since:0}})}); const j = await r.json(); const v = j.value || {}; const b = (v.bots || []).find(x => x.name === 'Probe-Bot') || {}; return JSON.stringify({instructions: b.instructions, label: b.label, model: b.model, keys: Object.keys(b).slice(0,25)}) })()"; }
echo "读 state：$(state | cut -c1-500)"
echo '--- 把输入框的值改掉再改回来（触发 input 事件），然后等'
node $G $CDP eval - "(()=>{const f=[...document.querySelectorAll('textarea')].find(e=>(e.getAttribute('placeholder')||'').includes('responsible')); const v=f.value; const set=x=>{const proto=Object.getPrototypeOf(f); Object.getOwnPropertyDescriptor(proto,'value').set.call(f,x); f.dispatchEvent(new Event('input',{bubbles:true}))}; set(v+' '); set(v); return 're-entered: '+JSON.stringify(f.value)})()" | cut -c1-160
node $G $CDP key - 'Tab' >/dev/null 2>&1
for i in $(seq 1 20); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6))" 2>/dev/null); case "$h" in *'Profile updated'*) echo "出现：$h"; break;; esac; sleep 0.5; done; echo "最后读到：$h" | cut -c1-300
echo "读 state：$(state | cut -c1-300)"
node $G $CDP shot - $S/02-after-instructions.png >/dev/null 2>&1
echo '--- 离开这个 Bot 再回来（点侧栏 Chief，再点 Probe-Bot），输入框里还是刚才的值吗'
node $G $CDP click - 'Chief, Chief of Staff' 2>/dev/null | cut -c1-100 || node $G $CDP eval - "(()=>{const b=document.querySelector('button.bt-row[aria-label=Chief]'); if(b){b.click(); return 'clicked Chief'} return 'no Chief row: '+[...document.querySelectorAll('button.bt-row')].map(e=>e.getAttribute('aria-label')).join('|')})()" | cut -c1-160; sleep 2
node $G $CDP click - 'Probe-Bot, On it…' 2>/dev/null | cut -c1-100 || node $G $CDP eval - "(()=>{const b=[...document.querySelectorAll('button.bt-row')].find(e=>(e.getAttribute('aria-label')||'').startsWith('Probe-Bot')); if(b){b.click(); return 'clicked Probe-Bot'} return 'no Probe-Bot row'})()" | cut -c1-160; sleep 2
node $G $CDP eval - "(()=>{const f=[...document.querySelectorAll('textarea')].find(e=>(e.getAttribute('placeholder')||'').includes('responsible')); return f?JSON.stringify(f.value):'none（详情面板没开）'})()" | cut -c1-160
echo "读 state：$(state | cut -c1-300)"