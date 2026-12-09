// CDP 探针：崩溃恢复判据脚本用的高层命令（Node 22 自带 WebSocket，不依赖别的包）。
// 用法：node crash-probe.mjs <CDP 端口> <命令> [参数…]
//   dismiss                       关掉隐私框（Turn all off）和更新框（Not now），最多等 20 秒
//   ready [毫秒]                  等团队窗口里的 /api/bot 能答；输出 {chief, worker, workerName, workerTurn}
//   send <会话 id> <文本>
//   worker-turn <worker 会话 id> <大于这个 turn 号> [毫秒]   等 worker 开始新的 turn；输出 turn 号或 timeout
//     （state 里 exchangeTurns 的数组会越来越长，最后一个元素才是最新的 turn 号——2026-12-08 第一次跑把它当成只有两个元素，白等了 90 秒）
//   failure-page [毫秒]           等启动窗口（file:// 页）出现 The local engine stopped；输出 true / false
//   retry                         在启动窗口点 Try again
//   paused [毫秒]                 等出现暂停的委派；输出 {ref, reason, kind, secs} 或 timeout
//   paused-count                  输出暂停的委派条数
//   continue                      在团队窗口点暂停委派卡片上的 Continue
//   chief                         输出 {sessionId, latestTurn, preview}
//   orch                          输出编排面摘要 {masterId, runtime, master, default, leaked, paused}
//   newpart <bot id>              调 new-part；输出原始结果
//   newpart-busy <bot id> <Chief 当前会话 id>   给 Chief 发一句话，等它忙起来（state 的 activity）后调 new-part；输出 busy=<状态> 加返回原文，或 never-refused
//     问的是个要多想一会儿的问题：一句话就能答完的问题，Chief 一两秒就空下来，碰不到「忙」这个窗口（2026-12-08 实测）。
//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果或 timeout
//   close                         Browser.close（优雅退出）
// 每个命令只输出一行。页面里的 /api/bot 一旦连不上（引擎被杀）就输出 ERR。
const [port, cmd, a1, a2, a3, a4, a5, a6] = process.argv.slice(2)
const T0 = Date.now(); const dbg = (...m) => { if (process.env.PROBE_DEBUG) console.error('[probe +' + (Date.now() - T0) + 'ms]', ...m) }
const pick = async () => {
  const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list', { signal: AbortSignal.timeout(5000) })).json(); dbg('json/list', pages.length)
  const want = (cmd === 'failure-page' || cmd === 'retry') ? /^file:/ : /^http:\/\/127\.0\.0\.1/
  return pages.filter(p => p.type === 'page' && want.test(p.url))[0] ?? pages.find(p => p.type === 'page')
}
const page = await pick()
if (!page) { console.log('ERR no page'); process.exit(3) }
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 8000); ws.onopen = () => { clearTimeout(t); res() }; ws.onerror = () => { clearTimeout(t); rej(new Error('ws')) } }); dbg('ws open', page.url.slice(0, 40))
let id = 0; const pending = new Map()
ws.onmessage = ev => { const m = JSON.parse(ev.data); const h = pending.get(m.id); if (h) { pending.delete(m.id); h(m) } }
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, m => m.error ? rej(new Error(method + ' ' + JSON.stringify(m.error))) : res(m.result)); ws.send(JSON.stringify({ id: i, method, params })) })
const within = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('CDP timeout ' + ms + 'ms')), ms))])
const evaluate = async (expression, ms) => {
  const _e = Date.now()
  const r = await within(send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }), ms || 20000)
  dbg('evaluate done', (Date.now() - _e))
  if (r.exceptionDetails) throw new Error('js: ' + String(r.exceptionDetails.exception?.description ?? JSON.stringify(r.exceptionDetails.exception?.value ?? r.exceptionDetails.text)).slice(0, 300))
  return r.result.value
}
const findJs = (text) => '(() => { const b = [...document.querySelectorAll("button")].find(e => e.getClientRects().length && e.innerText.trim() === ' + JSON.stringify(text) + '); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 } })()'
const clickText = async (text) => {
  const q = await evaluate(findJs(text)); if (!q) throw new Error('button not visible: ' + text)
  await send('Page.bringToFront')
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: q.x, y: q.y, buttons: 0 }); await new Promise(r => setTimeout(r, 80))
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: q.x, y: q.y, button: 'left', buttons: 1, clickCount: 1 }); await new Promise(r => setTimeout(r, 80))
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: q.x, y: q.y, button: 'left', buttons: 0 })
}
const STATE = '(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"state", payload:{since:0}})}); const j = await r.json(); if (!j.ok) throw new Error("state " + JSON.stringify(j).slice(0, 120)); return j.value })()'
const ORCH = '(async () => { const r = await fetch("/orchestrator/api/state", {headers:{"x-orchestrator-request":"1"}}); const j = await r.json(); const p = j.permissions || {}; const m = (p.sessions || []).find(s => s.role === "master" && s.sessionId === j.masterId) || null; return { status: r.status, masterId: j.masterId, runtime: j.health && j.health.runtime && j.health.runtime.state, master: m && (m.sandbox + "/" + m.approval + "/decorated=" + m.decorated), def: p.default && (p.default.sandbox + "/" + p.default.approval), leaked: (j.presets && j.presets.leaked) || null, paused: !!j.paused } })()'
const poll = async (expr, ms) => { const end = Date.now() + Number(ms); for (;;) { const v = await evaluate(expr); if (v !== null && v !== undefined && v !== false) return v; if (Date.now() > end) return null; await new Promise(r => setTimeout(r, 1000)) } }
let out
try {
  if (cmd === 'dismiss') {
    out = 'nothing-to-dismiss'; const end = Date.now() + 20000
    while (Date.now() < end) {
      const did = await evaluate('(() => { const b = s => [...document.querySelectorAll("button")].find(e => e.getClientRects().length && e.innerText.trim() === s); if (b("Turn all off")) { b("Turn all off").click(); return "privacy-off" } if (b("Not now")) { b("Not now").click(); return "update-not-now" } return "" })()')
      if (did) { out = did; break }
      await new Promise(r => setTimeout(r, 1000))
    }
  } else if (cmd === 'ready') {
    const v = await poll(STATE, a1 || 60000); if (!v) { out = 'timeout'; process.exitCode = 4 }
    else { const chief = (v.mainBotIds || [])[0]; const w = (v.bots || []).find(b => b.id !== chief); out = { chief, worker: w && w.id, workerName: w && w.name, workerTurn: w && (v.exchangeTurns || {})[w.id] } }
  } else if (cmd === 'send') out = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"send", payload:{sessionId:' + JSON.stringify(a1) + ', text:' + JSON.stringify(a2) + '}})}); return (await r.text()).slice(0, 80) })()')
  else if (cmd === 'worker-turn') {
    const t = await poll('(async () => { const v = await ' + STATE + '; const t = (v.exchangeTurns || {})[' + JSON.stringify(a1) + ']; const last = Array.isArray(t) ? t[t.length - 1] : 0; return last > ' + Number(a2) + ' ? last : null })()', a3 || 90000)
    out = t ?? 'timeout'; if (!t) process.exitCode = 4
  } else if (cmd === 'failure-page') {
    const v = await poll('(() => { const t = document.body.innerText; return t.includes("The local engine stopped") ? (t.match(/The local engine stopped[^\\n]*\\n[^\\n]*/) || [""])[0].slice(0, 140) : null })()', a1 || 15000)
    out = v ? { seen: true, text: v } : { seen: false }; if (!v) process.exitCode = 4
  } else if (cmd === 'retry') { await clickText('Try again'); out = 'clicked' }
  else if (cmd === 'continue') { await clickText('Continue'); out = 'clicked' }
  else if (cmd === 'paused') {
    const t0 = Date.now(); const v = await poll('(async () => { const v = await ' + STATE + '; const p = (v.work && v.work.paused) || []; return p.length ? { ref: p[0].ref, reason: p[0].reason, kind: p[0].kind, from: p[0].fromName, to: p[0].toName } : null })()', a1 || 60000)
    out = v ? Object.assign(v, { secs: Math.round((Date.now() - t0) / 1000) }) : 'timeout'; if (!v) process.exitCode = 4
  } else if (cmd === 'paused-count') out = String(await evaluate('(async () => { const v = await ' + STATE + '; return ((v.work && v.work.paused) || []).length })()'))
  else if (cmd === 'chief') out = await evaluate('(async () => { const v = await ' + STATE + '; const c = (v.bots || []).find(b => b.id === (v.mainBotIds || [])[0]) || {}; return { sessionId: c.sessionId, latestTurn: c.latestTurn, preview: String(c.preview || "").slice(0, 110) } })()')
  else if (cmd === 'orch') out = await evaluate(ORCH)
  else if (cmd === 'newpart') out = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 160) })()')
  else if (cmd === 'newpart-busy') {
    // 先等 state 里 Chief 的 activity 变成忙碌（thinking / sending / working…），再调 new-part——发完消息立刻调有时还没开始这一轮，会白等。
    await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"send", payload:{sessionId:' + JSON.stringify(a2) + ', text:"Take your time and answer in five short bullet points: what should our team work on next week?"}})}); return (await r.text()).slice(0, 60) })()')   // 2026-12-08 改这一段时把发消息这一步漏掉过，结果永远是 never-refused
    const busy = await poll('(async () => { const v = await ' + STATE + '; const a = (v.activity || {})[' + JSON.stringify(a1) + ']; return a ? String(a) : null })()', 15000)
    if (!busy) { out = 'never-refused'; process.exitCode = 4 }
    else out = 'busy=' + busy + ' ' + await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 160) })()')  } else if (cmd === 'newpart-idle') {
    const v = await poll('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); const t = await r.text(); return t.includes("\\"ok\\":true") ? t.slice(0, 160) : null })()', a2 || 60000)
    out = v ?? 'timeout'; if (!v) process.exitCode = 4
  } else if (cmd === 'activity') out = await evaluate('(async () => { const v = await ' + STATE + '; const a = (v.activity || {})[' + JSON.stringify(a1) + ']; return a === undefined ? "undefined" : String(a) })()')
  else if (cmd === 'navdump') {
    // 列出侧栏里可点击的条目（标签、文字、data-*、href），用来找「怎么切到某个 Bot 的会话页」。
    out = await evaluate('(() => [...document.querySelectorAll("button, a, [role=button], [role=tab], [data-session-id], [data-bot-id]")].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.x < 420 }).slice(0, 70).map(e => { const r = e.getBoundingClientRect(); return [e.tagName, Math.round(r.x), Math.round(r.y), (e.innerText || "").trim().replace(/\\n/g, " ").slice(0, 36), e.getAttribute("data-session-id") || e.getAttribute("data-bot-id") || e.getAttribute("aria-label") || e.getAttribute("title") || ""].join("¦") }))()')
  }
  else if (cmd === 'idle-look') {
    // 只看界面、不等状态接口（worker 等 job_output 时 state 的 activity 时有时无；自动判据不能靠它）。
    // 用法：idle-look <worker 会话 id> <Chief 会话 id> <段> [等侧栏变忙的上限毫秒=30000] [变忙后再等毫秒=10000] [等变闲的上限毫秒=60000]
    //   调用方先发消息派活，再立刻启动本命令。段 1：每 0.2 秒读侧栏，等 worker 那行出现「On it…」→ 再等几毫秒 → 读一次 state → 点侧栏切到 worker 页读界面，
    //   然后就返回（页面停在 worker 的会话页，方便截图）。段 2：每 0.3 秒读侧栏直到「在干活」的字样消失，再读一次 state。
    const WID = JSON.stringify(a1), CID = JSON.stringify(a2), MODE = JSON.stringify(a3 || '1'), WAITON = String(Number(a4 || 30000)), WAITMS = String(Number(a5 || 10000)), LIMIT = String(Number(a6 || 60000))
    const expr = "(async () => {\n  const t0 = Date.now()\n  const side = () => [...document.querySelectorAll(\"button[data-session-id], button[data-bot-id]\")].map(b => { const id = (b.getAttribute(\"data-session-id\") || b.getAttribute(\"data-bot-id\")); return (id === WID ? \"worker\" : id === CID ? \"chief\" : \"other\") + \"=\" + (b.innerText || \"\").replace(/\\s+/g, \" \").trim().slice(0, 70) })\n  const onIt = (s) => { const w = s.find(x => x.startsWith(\"worker=\")) || \"\"; return /On it|Work|Think|Run|Wait/.test(w.slice(7)) }\n  const click = (id) => { const el = [...document.querySelectorAll(\"button[data-session-id], button[data-bot-id]\")].find(b => (b.getAttribute(\"data-session-id\") || b.getAttribute(\"data-bot-id\")) === id && b.getClientRects().length); if (el) el.click(); return !!el }\n  const readUi = () => { const vis = e => e.getClientRects().length > 0; const bs = [...document.querySelectorAll(\"button\")].filter(vis); const label = b => ((b.getAttribute(\"aria-label\") || \"\") + \" \" + (b.getAttribute(\"title\") || \"\") + \" \" + (b.innerText || \"\")).trim(); const stop = bs.filter(b => /^(■|Stop|停止|Cancel)$/i.test(label(b)) || /stop|停止/i.test(label(b))).map(b => label(b).slice(0, 30)); const txt = (document.querySelector(\"main\") || document.body).innerText; const m = txt.match(/\\b(Working[^\\n]{0,40}|Thinking[^\\n]{0,40}|Running[^\\n]{0,40}|Waiting[^\\n]{0,40}|On it[^\\n]{0,20}|Delegating[^\\n]{0,40}|Paused[^\\n]{0,40}|Wait [^\\n]{0,60})/); return { stop, label: m ? m[0].slice(0, 80) : null, tail: txt.slice(-240).replace(/\\n/g, \" | \") } }\n  const readState = async () => { const _m = Date.now(); const r = await fetch(\"/api/bot\", { method: \"POST\", headers: { \"content-type\": \"application/json\" }, body: JSON.stringify({ endpoint: \"state\", payload: { since: 0 } }) }); const j = await r.json(); const v = j.value || {}; const ms = Date.now() - _m; const ac = (id) => { const x = (v.activity || {})[id]; return x === undefined || x === null ? \"idle\" : String(x) }; return { ms, actW: ac(WID), actC: ac(CID) } }\n  const lat = []\n  const sleep = (ms) => new Promise(r => setTimeout(r, ms))\n  if (MODE === \"2\") {\n    const series = []; let tOff = null; let last = \"\"\n    while (Date.now() - t0 < LIMIT) { const _b = Date.now(); const s = side(); lat.push(Date.now() - _b); const w = s.find(x => x.startsWith(\"worker=\")) || \"\"; const c = s.find(x => x.startsWith(\"chief=\")) || \"\"; const k = w.slice(7) + \" ‖ \" + c.slice(6); if (k !== last) { series.push([Date.now() - t0, k]); last = k } if (!onIt(s)) { tOff = Date.now(); break } await sleep(300) }\n    const state = await readState()\n    return { t0, tOff, series, state, lat: { max: Math.max(...lat), over500: lat.filter(d => d > 500).length, n: lat.length }, done: true }\n  }\n  let s0 = side(); let tOn = null; let sOn = null\n  while (Date.now() - t0 < WAITON) { const s = side(); if (onIt(s)) { tOn = Date.now(); sOn = s; break } await sleep(200) }\n  if (tOn === null) return { never: \"on-it\", s0, done: false }\n  await sleep(WAITMS)\n  const at = Date.now(); const side1 = side(); const stateMid = await readState()\n  const wnav = click(WID); await sleep(1200)\n  const worker = readUi(); const workerAt = Date.now(); const sideW = side()\n  return { t0, tOn, sOn, at, side1, stateMid, worker: Object.assign({ nav: wnav }, worker), workerAt, sideW, done: true }\n})()".replaceAll('WID', WID).replaceAll('CID', CID).replaceAll('MODE', MODE).replaceAll('WAITON', WAITON).replaceAll('WAITMS', WAITMS).replaceAll('LIMIT', LIMIT)
    const v = await evaluate(expr, 170000)
    if (!v || !v.done) { out = v || 'timeout'; if (v && v.never) process.exitCode = 4 } else out = v
  }
  else if (cmd === 'uistate') {
    // 切到这个 Bot 的会话页并读「在干活」的可见指示。用法：uistate <会话 id> <Bot 名>。输出 {nav, busy, label, stop}。
    const id = JSON.stringify(a1); const name = JSON.stringify(a2 || '')
    const nav = await evaluate('(async () => { const all = [...document.querySelectorAll("button, a, [role=button], li, [data-session-id], [data-bot-id]")].filter(e => e.getClientRects().length); const byId = e => (e.dataset && (e.dataset.sessionId === ' + id + ' || e.dataset.botId === ' + id + ')) || String(e.getAttribute("href") || "").includes(' + id + '); const el = all.find(byId) || all.find(e => e.innerText && e.innerText.trim() === ' + name + ' && e.innerText.length < 60); if (el) { el.click(); await new Promise(r => setTimeout(r, 1500)); return "clicked" } return "no-nav" })()')
    const v = await evaluate('(() => { const vis = e => e.getClientRects().length > 0; const bs = [...document.querySelectorAll("button")].filter(vis); const label = b => ((b.getAttribute("aria-label") || "") + " " + (b.getAttribute("title") || "") + " " + (b.innerText || "")).trim(); const stop = bs.some(b => /^(■|Stop|停止|Cancel)$/i.test(label(b)) || /stop|停止/i.test((b.getAttribute("aria-label") || "") + " " + (b.getAttribute("title") || ""))); const txt = (document.querySelector("main") || document.body).innerText; const m = txt.match(/\\b(Working[^\\n]{0,40}|Thinking[^\\n]{0,40}|Running[^\\n]{0,40}|Waiting[^\\n]{0,40}|Delegating[^\\n]{0,40})/); return { nav: ' + JSON.stringify(nav) + ', busy: stop || !!m, label: m ? m[0].slice(0, 60) : null, stop } })()')
    out = v
  }
  else if (cmd === 'close') { await send('Browser.close'); await new Promise(r => setTimeout(r, 1000)); out = 'Browser.close sent' }
  else { out = 'usage'; process.exitCode = 2 }
} catch (e) { out = 'ERR ' + String(e.message).slice(0, 200); process.exitCode = 3 }
dbg('done')
console.log(typeof out === 'string' ? out : JSON.stringify(out))
ws.close()
setTimeout(() => process.exit(process.exitCode || 0), 200).unref?.()
process.exit(process.exitCode || 0)
