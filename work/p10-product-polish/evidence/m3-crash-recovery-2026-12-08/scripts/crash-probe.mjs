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
//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果，或 timeout 加最后一次 new-part 的返回
//   close                         Browser.close（优雅退出）
// 每个命令只输出一行。页面里的 /api/bot 一旦连不上（引擎被杀）就输出 ERR。
const [port, cmd, a1, a2, a3] = process.argv.slice(2)
const pick = async () => {
  const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list', { signal: AbortSignal.timeout(5000) })).json()
  const want = (cmd === 'failure-page' || cmd === 'retry') ? /^file:/ : /^http:\/\/127\.0\.0\.1/
  return pages.filter(p => p.type === 'page' && want.test(p.url))[0] ?? pages.find(p => p.type === 'page')
}
const page = await pick()
if (!page) { console.log('ERR no page'); process.exit(3) }
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 8000); ws.onopen = () => { clearTimeout(t); res() }; ws.onerror = () => { clearTimeout(t); rej(new Error('ws')) } })
let id = 0; const pending = new Map()
ws.onmessage = ev => { const m = JSON.parse(ev.data); const h = pending.get(m.id); if (h) { pending.delete(m.id); h(m) } }
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, m => m.error ? rej(new Error(method + ' ' + JSON.stringify(m.error))) : res(m.result)); ws.send(JSON.stringify({ id: i, method, params })) })
const within = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('CDP timeout ' + ms + 'ms')), ms))])
const evaluate = async expression => {
  const r = await within(send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }), 20000)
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
// 轮询要容错：引擎刚被杀、刚重启的那一两秒里，页面里的 fetch("/api/bot") 会抛 Failed to fetch；以前这会直接变成 ERR 让判据立刻判失败（2026-12-09 00:15 那次 C3 就是这样），
// 现在当作「还没好」继续等到期限，超时时带上最后一次的出错内容。
let lastPollErr = ''
const NEWPART_POLL_MS = 3000
const poll = async (expr, ms) => { const end = Date.now() + Number(ms); for (;;) { let v = null; try { v = await evaluate(expr); lastPollErr = '' } catch (e) { lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) } if (v !== null && v !== undefined && v !== false) return v; if (Date.now() > end) return null; await new Promise(r => setTimeout(r, 1000)) } }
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
    out = v ? Object.assign(v, { secs: Math.round((Date.now() - t0) / 1000) }) : 'timeout' + (lastPollErr ? '（最后一次页面求值出错：' + lastPollErr + '）' : ''); if (!v) process.exitCode = 4
  } else if (cmd === 'busy') {
    // 侧栏里某个 Bot 现在在不在干活（true / false；侧栏里找不到这一行回 none）。依据同 idle-look 命令的说明。
    out = await evaluate('(() => { const b = [...document.querySelectorAll("button[data-session-id], button[data-bot-id]")].find(e => (e.getAttribute("data-session-id") || e.getAttribute("data-bot-id")) === ' + JSON.stringify(a1) + '); if (!b) return "none"; const label = b.getAttribute("aria-label") || ""; const status = b.getAttribute("data-status") || b.getAttribute("title") || ""; return /(^|,\\s*)Working(\\s*,|$)/.test(label) || status.split("\\n").some(l => /…$/.test(l.trim())) ? "true" : "false" })()')
  } else if (cmd === 'activity') { out = await evaluate('(async () => { const v = await ' + STATE + '; const a = (v.activity || {})[' + JSON.stringify(a1) + ']; return a === undefined ? "undefined" : String(a) })()') }
  else if (cmd === 'recover') {
    // Try again 之后等两种恢复形态之一（2026-12-09 实测两种都出现过，取决于引擎死的那一刻有没有工具调用正在进行）：
    //   paused = 委派被暂停、等人决定（work.paused 有条目；见过 reason 是 interrupted_tools）
    //   auto   = 没有要人决定的委派，worker 自己开了新一轮（turn 编号超过被杀时的那一轮）
    // 用法：recover <worker Bot id> <被杀时 worker 的 turn 编号> [上限毫秒=60000]
    const t0 = Date.now()
    const v = await poll('(async () => { const v = await ' + STATE + '; const p = (v.work && v.work.paused) || []; if (p.length) return { form: "paused", ref: p[0].ref, reason: p[0].reason, kind: p[0].kind, from: p[0].fromName, to: p[0].toName }; const a = (v.exchangeTurns || {})[' + JSON.stringify(a1) + ']; const t = Array.isArray(a) ? a[a.length - 1] : (a || 0); return t > ' + String(Number(a2 || 0)) + ' ? { form: "auto", turn: t } : null })()', a3 || 60000)
    out = v ? Object.assign(v, { secs: Math.round((Date.now() - t0) / 1000) }) : 'timeout' + (lastPollErr ? '（最后一次页面求值出错：' + lastPollErr + '）' : ''); if (!v) process.exitCode = 4
  } else if (cmd === 'paused-count') out = String(await evaluate('(async () => { const v = await ' + STATE + '; return ((v.work && v.work.paused) || []).length })()'))
  else if (cmd === 'card') {
    // 等团队窗口里出现带 Continue 的卡片（暂停的委派），回按钮文字和卡片上的一段话；期限内没出现回 timeout。
    // 用法：card [上限毫秒=30000]。状态里有暂停的委派不等于界面上看得到：Try again 之后头几秒团队窗口还在启动画面里。
    const t0 = Date.now()
    const v = await poll('(() => { const vis = e => e.getClientRects().length > 0; const b = [...document.querySelectorAll("button")].filter(vis).find(e => /^(Continue|继续)/.test((e.innerText || "").trim())); return b ? { button: b.innerText.trim().slice(0, 60), card: ((b.closest("div, section, article") || b).innerText || "").replace(/\\s+/g, " ").slice(0, 200) } : null })()', a1 || 30000)
    out = v ? Object.assign(v, { secs: Math.round((Date.now() - t0) / 1000) }) : 'timeout' + (lastPollErr ? '（最后一次页面求值出错：' + lastPollErr + '）' : ''); if (!v) process.exitCode = 4
  }
  else if (cmd === 'chief') out = await evaluate('(async () => { const v = await ' + STATE + '; const c = (v.bots || []).find(b => b.id === (v.mainBotIds || [])[0]) || {}; return { sessionId: c.sessionId, latestTurn: c.latestTurn, preview: String(c.preview || "").slice(0, 110) } })()')
  else if (cmd === 'orch') out = await evaluate(ORCH)
  else if (cmd === 'newpart') out = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 160) })()')
  else if (cmd === 'newpart-busy') {
    // 先等 state 里 Chief 的 activity 变成忙碌（thinking / sending / working…），再调 new-part——发完消息立刻调有时还没开始这一轮，会白等。
    await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"send", payload:{sessionId:' + JSON.stringify(a2) + ', text:"Take your time and answer in five short bullet points: what should our team work on next week?"}})}); return (await r.text()).slice(0, 60) })()')   // 2026-12-08 改这一段时把发消息这一步漏掉过，结果永远是 never-refused
    const busy = await poll('(async () => { const v = await ' + STATE + '; const a = (v.activity || {})[' + JSON.stringify(a1) + ']; return a ? String(a) : null })()', 15000)
    if (!busy) { out = 'never-refused'; process.exitCode = 4 }
    else out = 'busy=' + busy + ' ' + await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 160) })()')  } else if (cmd === 'newpart-idle') {
    // <newpart-idle>
    // 自己轮询，不用上面的 poll：超时的时候要带上最后一次 new-part 的返回（以前只打 timeout——第 38 轮第 4 遍清单第 5 步不过，
    // 从输出里看不出是被什么拦下的；其实是一件没做完的委派和一个没回答的提问，K-081）。每 NEWPART_POLL_MS 试一次。
    const end = Date.now() + Number(a2 || 60000)
    let last = '', v = null
    for (;;) {
      try {
        last = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 200) })()')
        lastPollErr = ''
      } catch (e) { lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) }
      if (last.includes('"ok":true')) { v = last.slice(0, 160); break }
      if (Date.now() >= end) break
      await new Promise(r => setTimeout(r, NEWPART_POLL_MS))
    }
    out = v ?? 'timeout' + (last ? '（最后一次 new-part 的返回：' + last + '）' : '') + (lastPollErr ? '（最后一次页面求值出错：' + lastPollErr + '）' : '')
    if (!v) process.exitCode = 4
    // </newpart-idle>
  } else if (cmd === 'close') { await send('Browser.close'); await new Promise(r => setTimeout(r, 1000)); out = 'Browser.close sent' }
  else { out = 'usage'; process.exitCode = 2 }
} catch (e) { out = 'ERR ' + String(e.message).slice(0, 200); process.exitCode = 3 }
console.log(typeof out === 'string' ? out : JSON.stringify(out))
// 显式退出：只调 ws.close() 时进程会等关闭握手或保活连接，拖到外层 timeout 才返回（第 12 轮在 idle-look 那份副本里修过）。
ws.close()
setTimeout(() => process.exit(process.exitCode || 0), 200).unref?.()
process.exit(process.exitCode || 0)
