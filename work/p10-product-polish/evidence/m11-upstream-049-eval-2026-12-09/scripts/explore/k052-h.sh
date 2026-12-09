set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
CDP=9447; H=/tmp/dsbot-trial-049/home-fresh
PROBE="timeout 60 node $P/crash-probe.mjs $CDP"
CH=$($PROBE ready 60000 | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])')
echo "chief=$CH"
echo '--- 等 12 秒再看 Chief 聊天页有没有出现 Profile updated（Maybe 节流/延迟）'
sleep 12
node $P/crash-probe.mjs $CDP eval 2>/dev/null || true
timeout 60 node - $CDP $CH <<'EOF'
const [port, chief] = process.argv.slice(2)
const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()
const t = pages.filter(p => p.type === 'page' && /^http:\/\/127\.0\.0\.1/.test(p.url))[0]
const ws = new WebSocket(t.webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const pending = new Map()
ws.onmessage = ev => { const m = JSON.parse(ev.data); const h = pending.get(m.id); if (h) { pending.delete(m.id); h(m) } }
const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => (await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result.result.value
console.log('页面文字里 Profile updated 出现次数：', await ev('document.body.innerText.split("Profile updated").length - 1'))
console.log('bot-events 元素：', await ev('JSON.stringify([...document.querySelectorAll(".bt-event")].map(e => e.innerText.trim()).slice(-6))'))
console.log('聊天区滚到底了再数：', await ev('(() => { const sc = [...document.querySelectorAll("*")].filter(e => e.scrollHeight > e.clientHeight + 200 && getComputedStyle(e).overflowY !== "visible"); sc.forEach(e => { e.scrollTop = e.scrollHeight }); return sc.length })()'))
await new Promise(r => setTimeout(r, 1500))
console.log('滚动后 Profile updated 出现次数：', await ev('document.body.innerText.split("Profile updated").length - 1'))
console.log('bt-event：', await ev('JSON.stringify([...document.querySelectorAll(".bt-event")].map(e => e.innerText.trim()).slice(-6))'))
ws.close(); process.exit(0)
EOF