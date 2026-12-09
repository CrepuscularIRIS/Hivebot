set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052; H=/tmp/dsbot-trial-049/home-fresh
node $G $CDP type - 'placeholder=What this Bot is responsible for' '记录验收结果' | cut -c1-110
T0=$(date +%s%3N); found=no
for i in $(seq 1 40); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6))" 2>/dev/null); case "$h" in *'Profile updated'*) found="第 $(( $(date +%s%3N) - T0 )) 毫秒"; break;; esac; sleep 0.5; done
echo "打完字后 Profile updated：$found；最后读到：$h" | cut -c1-400
node $G $CDP shot - $S/02-after-instructions.png >/dev/null 2>&1
python3 - <<'EOF'
import json
d = json.load(open('/tmp/dsbot-trial-049/home-fresh/.ds-bot/bot/state.json'))
print('state.json 里 Probe-Bot 的 instructions:', [repr(b.get('instructions')) for b in d.get('bots', []) if b.get('name') == 'Probe-Bot'])
EOF
echo '--- 按 Tab 离开输入框之后'
node $G $CDP key - 'Tab' >/dev/null 2>&1
for i in $(seq 1 20); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6))" 2>/dev/null); case "$h" in *'Profile updated'*) found="Tab 之后第 $i 次读到"; break;; esac; sleep 0.5; done
echo "Tab 之后 Profile updated：$found；最后读到：$h" | cut -c1-400
echo '--- 输入框现在的值'; node $G $CDP eval - "(()=>{const f=[...document.querySelectorAll('textarea')].find(e=>(e.getAttribute('placeholder')||'').includes('responsible')); return f?JSON.stringify(f.value):'none'})()" | cut -c1-160