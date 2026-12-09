// 测试员的「手」：经 CDP 在 DS-Bot 的窗口页里看文字、点按钮（代替人手点界面）。只做 README 让使用者做的事。
// 用法：node cdp.mjs <端口> pages
//       node cdp.mjs <端口> text <url 片段|-> [最多字符数=1500]
//       node cdp.mjs <端口> eval <url 片段|-> <表达式>
//       node cdp.mjs <端口> click <url 片段|-> <按钮文字>
//       node cdp.mjs <端口> close        （Browser.close：等同托盘菜单的 Quit DS Bot）
const [port, cmd, a1, a2] = process.argv.slice(2)
const J = async (u) => (await fetch(u)).json()
const pages = async () => (await J('http://127.0.0.1:' + port + '/json/list')).filter((t) => t.type === 'page')
async function session(t) {
  const ws = new WebSocket(t.webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws ' + t.url)) })
  let id = 0
  const pending = new Map()
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } }
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  return { send, close: () => ws.close() }
}
async function evaluate(t, expression) {
  const s = await session(t)
  const r = await s.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  s.close()
  if (r.error) throw new Error(r.error.message)
  if (r.result.exceptionDetails) throw new Error((r.result.exceptionDetails.exception && r.result.exceptionDetails.exception.description) || JSON.stringify(r.result.exceptionDetails).slice(0, 300))
  return r.result.result.value
}
const pick = (list) => (a1 === '-' ? list : list.filter((t) => t.url.includes(a1)))
// 页面表达式里不写反斜杠：空白类用 String.fromCharCode 拼，换行同理。
const NL = 'String.fromCharCode(10)'
const WS = 'new RegExp("[ " + String.fromCharCode(9) + String.fromCharCode(10) + String.fromCharCode(13) + "]{2,}", "g")'
const NORM = '(s) => (s || "").split(' + WS + ').join(" ").trim()'
const CLICK = (want) => '(() => { const want = ' + JSON.stringify(want) + '; const norm = ' + NORM + '; const els = [...document.querySelectorAll("button,[role=button],a,[role=menuitem],[role=option]")].filter((e) => e.getClientRects().length > 0); const label = (e) => norm(e.textContent) + " " + norm(e.getAttribute("aria-label")) + " " + norm(e.title); const exact = els.filter((e) => [norm(e.textContent), norm(e.getAttribute("aria-label")), norm(e.title)].includes(want)); const part = exact.length ? exact : els.filter((e) => label(e).includes(want)); if (!part.length) return "NOT FOUND: " + want + " | visible buttons: " + els.map((e) => norm(e.textContent).slice(0, 36)).join(" / ").slice(0, 900); part[0].click(); return "clicked: " + norm(part[0].textContent).slice(0, 60) })()'
const TEXT = (n) => '(() => { const NL = ' + NL + '; const t = document.body ? document.body.innerText : ""; return t.split(NL + NL).join(NL).slice(0, ' + n + ') })()'
if (cmd === 'pages') { for (const t of await pages()) console.log(t.title.slice(0, 50) + ' | ' + t.url.slice(0, 70)) }
else if (cmd === 'close') { const v = await J('http://127.0.0.1:' + port + '/json/version'); const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws')) }); ws.send(JSON.stringify({ id: 1, method: 'Browser.close' })); await new Promise((r) => setTimeout(r, 1200)); console.log('Browser.close sent') }
else if (cmd === 'text' || cmd === 'eval' || cmd === 'click') {
  const ts = pick(await pages())
  if (!ts.length) { console.log('NO PAGE matching ' + a1); process.exit(3) }
  for (const t of ts) {
    const expr = cmd === 'text' ? TEXT(Number(a2 || 1500)) : cmd === 'eval' ? a2 : CLICK(a2)
    try { const v = await evaluate(t, expr); console.log('[' + t.title.slice(0, 40) + ' | ' + t.url.slice(0, 44) + '] ' + (typeof v === 'string' ? v : JSON.stringify(v))) }
    catch (e) { console.log('[' + t.title.slice(0, 40) + '] ERROR ' + e.message); process.exitCode = 4 }
  }
} else { console.log('usage: pages | text <url|-> [n] | eval <url|-> <expr> | click <url|-> <text> | close'); process.exitCode = 2 }
process.exit(process.exitCode || 0)
