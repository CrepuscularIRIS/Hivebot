set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
CDP=9447; S=/tmp/r25/k052; H=/tmp/dsbot-trial-049/home-fresh
node $G $CDP eval - "(()=>{const b=document.querySelector('button.bt-row[aria-label=\"Probe-Bot, Hi! I\'m a new Bot\"]')||[...document.querySelectorAll('button.bt-row')].find(e=>(e.getAttribute('aria-label')||'').startsWith('Probe-Bot')); if(b){b.click(); return 'opened Probe-Bot'} return 'no row'})()" | cut -c1-120; sleep 2
echo '--- 点开 Probe-Bot 的聊天：页面上有没有 Profile updated（说明它只是不在详情面板里显示）'
node $G $CDP eval - "JSON.stringify({title:document.title, hits:(document.body.innerText.match(/[^\\n]*(Profile updated|Picked up)[^\\n]*/g)||[]).slice(0,6), events:[...document.querySelectorAll('.bt-event')].map(e=>e.innerText.trim()).slice(-5)})" | cut -c1-700
node $G $CDP shot - $S/03-probe-bot-chat.png >/dev/null 2>&1
echo '--- 等它把开场说完再填职责（照 0.4.7 的做法：开场问候还在时不下发 update）'
for i in $(seq 1 30); do busy=$(node $G $CDP eval - "JSON.stringify({busy:/On it…|Thinking…/.test(document.body.innerText), composer:(document.querySelector('textarea[aria-label^=\"Message\"]')||{}).disabled===true})" 2>/dev/null); case "$busy" in *'"busy":false'*) break;; esac; sleep 1; done; echo "busy=$busy 用了 $i 秒"
node $G $CDP type - 'placeholder=What this Bot is responsible for' '记录验收结果二号' | cut -c1-100
for i in $(seq 1 30); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(Profile updated)[^\\n]*/g)||[]).slice(0,4))" 2>/dev/null); case "$h" in *'Profile updated'*) echo "Profile updated：第 $i 次读到"; break;; esac; sleep 0.5; done; echo "最后读到：$h" | cut -c1-300
node $G $CDP shot - $S/04-after-instructions-idle.png >/dev/null 2>&1
echo '--- 这个 Bot 的会话文件里有没有 update 行'
PID=$(python3 - <<'EOF'
import json
d = json.load(open('/tmp/dsbot-trial-049/home-fresh/.ds-bot/bot/state.json'))
print(next((b.get('sessionId') or '' for b in d.get('bots', []) if b.get('name') == 'Probe-Bot'), ''))
EOF
)
echo "Probe-Bot 的 sessionId=$PID"
grep -rl "Profile was updated\|profile was updated\|instructions now read" "$H/.ds-bot" --include=*.json --include=*.jsonl 2>/dev/null | head -n 4 | cut -c1-200