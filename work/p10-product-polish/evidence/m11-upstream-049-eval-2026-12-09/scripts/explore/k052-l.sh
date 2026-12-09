set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052; H=/tmp/dsbot-trial-049/home-fresh; ID=session-6a1c15b7-e337-4dda-ac95-d4b73fcbe6fa
STATE() { node $G $CDP eval - "(async () => { const r = await fetch('/api/bot', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({endpoint:'state', payload:{since:0}})}); const v = (await r.json()).value; const b = (v.bots || []).find(x => x.id === '$ID') || {}; return JSON.stringify({instructions: b.instructions, latestTurn: b.latestTurn, preview: String(b.preview||'').slice(0,60)}) })()" | sed 's/^\[[^]]*\] //'; }
echo "现在：$(STATE)"
node $G $CDP eval - "(()=>{const f=[...document.querySelectorAll('textarea')].find(e=>(e.getAttribute('placeholder')||'').includes('responsible')); const set=x=>{Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(f,x); f.dispatchEvent(new Event('input',{bubbles:true})); f.dispatchEvent(new Event('change',{bubbles:true}))}; f.focus(); set('记录验收结果二号'); f.blur(); return 'set+blur: '+JSON.stringify(f.value)})()" | cut -c1-160
for i in $(seq 1 12); do s=$(STATE); case "$s" in *'记录验收结果二号'*) echo "第 $i 次读到已保存：$s"; break;; esac; sleep 1; done; echo "state：$(STATE)"
for i in $(seq 1 10); do h=$(node $G $CDP eval - "JSON.stringify((document.body.innerText.match(/[^\\n]*(Profile updated)[^\\n]*/g)||[]).slice(0,4))" 2>/dev/null); case "$h" in *'Profile updated'*) echo "Profile updated：第 $i 次读到"; break;; esac; sleep 0.5; done; echo "提示条：$h" | cut -c1-200
echo '--- 用 API 直接问：这个 Bot 的会话里有几条消息、有没有 update 角色（看会话库）'
DB=$(ls $H/.ds-bot/storages/session_projcache/*.sqlite* $H/.ds-bot/storages/session_projcache/*.db 2>/dev/null | head -n 1); echo "库：$DB"
python3 - "$ID" <<'EOF'
import json, pathlib, sys
root = pathlib.Path('/tmp/dsbot-trial-049/home-fresh/.ds-bot/storages/session_projcache')
id = sys.argv[1]
hits = []
for p in root.rglob('*'):
    if p.is_file() and p.suffix in ('.json', '.jsonl'):
        try: t = p.read_text(encoding='utf-8')
        except Exception: continue
        if 'instructions now read' in t: hits.append(str(p.relative_to(root)))
print('含「instructions now read」的会话文件：', hits[:6], '共', len(hits))
EOF