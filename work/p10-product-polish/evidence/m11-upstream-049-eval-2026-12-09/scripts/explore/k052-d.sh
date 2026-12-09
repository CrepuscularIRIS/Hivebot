set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052
sleep 6
echo '--- 等 Bot 开场完了之后：页面标题、带 updated/saved 的可见文字'; node $G $CDP eval - "JSON.stringify({title:document.title, hits:(document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6), busy:/On it…|Thinking…/.test(document.body.innerText)})" | cut -c1-600
node $G $CDP type - 'aria=Instructions' '记录验收结果' | cut -c1-110
T0=$(date +%s%3N)
for i in $(seq 1 40); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6))" 2>/dev/null); case "$h" in *'Profile updated'*) echo "Profile updated 在第 $(( ($(date +%s%3N) - T0) )) 毫秒出现"; break;; esac; sleep 0.5; done
echo "最后读到：$h" | cut -c1-400
node $G $CDP shot - $S/02-after-instructions.png >/dev/null 2>&1
echo '--- 焦点元素'; node $G $CDP eval - "(()=>{const a=document.activeElement; return a?a.tagName+' '+(a.getAttribute('aria-label')||a.getAttribute('placeholder')||''):'none'})()" | cut -c1-160
echo '--- 按 Tab（离开输入框）之后'; node $G $CDP key - 'Tab' >/dev/null 2>&1; sleep 1.5
for i in $(seq 1 20); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(updated|saved|Saved)[^\\n]*/g)||[]).slice(0,6))" 2>/dev/null); case "$h" in *'Profile updated'*) echo "Profile updated 在 Tab 之后第 $i 次读到"; break;; esac; sleep 0.5; done; echo "最后读到：$h" | cut -c1-400
python3 -c "import json;d=json.load(open('$H0/none'))" 2>/dev/null; echo '--- state.json 里 Probe-Bot 的 instructions'; python3 - <<'EOF'
import json
d = json.load(open('/tmp/dsbot-trial-049/home-fresh/.ds-bot/bot/state.json'))
for b in d.get('bots', []):
    if b.get('name') == 'Probe-Bot': print(repr(b.get('instructions')))
EOF