set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052
echo '--- 给 Probe-Bot 发一句话，让它接一轮（0.4.9 是「再发消息时把更新带进去」？），看它的聊天里有没有出现 Profile updated'
node $G $CDP type - 'placeholder=Message Probe-Bot' 'Reply with exactly the word READY and nothing else. Do not use any tools.' | cut -c1-90; node $G $CDP key - 'Enter' >/dev/null 2>&1
for i in $(seq 1 30); do h=$(node $G $CDP eval - "JSON.stringify({ready:(document.body.innerText.match(/READY/g)||[]).length, hits:(document.body.innerText.match(/[^\\n]*(Profile updated|profile)[^\\n]*/gi)||[]).slice(0,6), events:[...document.querySelectorAll('.bt-event')].map(e=>e.innerText.trim()).slice(-5)})" 2>/dev/null); n=$(printf '%s' "$h" | grep -o 'READY' | wc -l); [ "$n" -ge 2 ] && break; sleep 2; done
echo "第 $i 次：$h" | cut -c1-900
node $G $CDP shot - $S/05-after-first-message.png >/dev/null 2>&1
echo '--- 会话文件里找 update（现在应该有了）'; grep -rlE 'instructions now read|Your profile was updated' /tmp/dsbot-trial-049/home-fresh/.ds-bot --include=*.json --include=*.jsonl 2>/dev/null | head -n 4 | cut -c1-220