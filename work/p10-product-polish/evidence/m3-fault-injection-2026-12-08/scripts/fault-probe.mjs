// fault-probe.mjs <CDP 端口> <命令> [参数] —— 故障注入判据用的小探针（Node 22，自带 WebSocket）。每个命令只输出一行。
//   state                      {chief, turn, act, prev, paused, others}：Chief 的会话、最新 turn 号、忙碌状态、最后一条消息、暂停的委派数、除 Chief 以外正在忙的 Bot
//   send <会话> <文本>          给这个会话发一句话（和界面的输入框走同一个接口）
//   tail [字数]                 团队窗口界面文字的末尾（默认 800 字）
//   wait-text <子串> <毫秒>      等界面文字里出现这个子串；输出 found <秒> 或 timeout（退出码 4）
//   count-text <子串>            界面文字里这个子串现在出现几次
//   wait-text-count <子串> <次数> <毫秒>   等出现次数超过这个数（用来只认新出现的文字）；输出 found <秒> 或 timeout（退出码 4）
//   wait-reply <turn 号> <毫秒>  等 Chief 的 turn 号超过这个值且空闲；输出 {turn, prev, secs} 或 timeout（退出码 4）
//   wait-idle <毫秒>             等 Chief 空下来（没有在进行的一轮）；输出 idle <秒> 或 busy→idle <秒> 或 timeout（退出码 4）
//   wait-quiet <毫秒>            等整个 home 安静：Chief 空闲，别的 Bot 也都没有在进行的一轮（连续两次读数都是）；输出 quiet <秒> 或 busy(谁:状态,…)->quiet <秒> 或 timeout（退出码 4）
//   click-last <按钮文字>        用真实鼠标点最后一个可见的同名按钮；输出 clicked 或 not-found（退出码 4）
//   dismiss                     关首启隐私框（Turn all off）与更新框（Not now）
//   pick-model <模型名> <毫秒>     等 Chief 出现并给它选模型（update-bot）；输出 Chief 的会话 id 或 timeout（退出码 4）
//   has-model                   Chief 现在用的模型名（没有就空串）
//   set-key <key 文件> <毫秒>     第 27 轮（K-049）：不带环境变量时，在 DS-Bot 自己的设置里粘 key：首屏 Open settings → Models → LiteLLM (local) → API key 里打 key、回车；
//                                输出 {steps, saved, masked, first, secs}；key 只从文件读，不进命令行、不打印
//   first-screen [毫秒=20000]    第 27 轮：首屏是哪种样子：no-model / pick / ready / other:<前 60 字>
//   open-chat                   第 27 轮：从设置回到 Chief 的聊天（点侧栏里的 Chief）；输出 back 或 not-found（退出码 4）
const [port, cmd, a1, a2, a3] = process.argv.slice(2)
const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list', { signal: AbortSignal.timeout(5000) })).json()
const page = pages.filter(p => p.type === 'page' && /^http:\/\/127\.0\.0\.1/.test(p.url))[0]
if (!page) { console.log('ERR no page'); process.exit(3) }
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((res, rej) => { const t = setTimeout(() => rej(new Error('ws open timeout')), 8000); ws.onopen = () => { clearTimeout(t); res() }; ws.onerror = () => { clearTimeout(t); rej(new Error('ws')) } })
let id = 0; const pending = new Map()
ws.onmessage = ev => { const m = JSON.parse(ev.data); const h = pending.get(m.id); if (h) { pending.delete(m.id); h(m) } }
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, m => m.error ? rej(new Error(method)) : res(m.result)); ws.send(JSON.stringify({ id: i, method, params })) })
const within = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('CDP timeout ' + ms + 'ms')), ms))])
const evaluate = async expression => {
  const r = await within(send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }), 45000)
  if (r.exceptionDetails) throw new Error('js: ' + String(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text).slice(0, 200))
  return r.result.value
}
const sleep = ms => new Promise(r => setTimeout(r, ms))
const poll = async (expr, ms) => { const end = Date.now() + Number(ms); for (;;) { const v = await evaluate(expr); if (v !== null && v !== undefined && v !== false) return v; if (Date.now() > end) return null; await sleep(1000) } }
// 下面三个都是纯函数，写成一行：测试（scripts/tests/fault_probe_quiet_test.py）原样取出去用 node 跑。
// Chief 是主 Bot；OTHERS 是除 Chief 以外、有正在进行的一轮的 Bot（「名字:状态」）；QUIET 是「整个 home 安静」。
// 第 32 轮加（K-060）：只等 Chief 空闲不够——fresh-boot 刚建好的 home 上 worker 可能还在收尾，它的回报会占掉对照消息后面那一轮。
const CHIEF = v => (v.bots || []).find(b => b.id === (v.mainBotIds || [])[0])
const OTHERS = v => (v.bots || []).filter(b => b.sessionId && b.sessionId !== (CHIEF(v) || {}).sessionId && (v.activity || {})[b.sessionId]).map(b => (b.name || b.id) + ':' + String((v.activity || {})[b.sessionId]))
const QUIET = v => !!v && v.act === '-' && (v.others || []).length === 0
// wait-quiet 的循环（K-060）：read 每次给一份 state（读不到给 null）；连续两次 QUIET 才算安静，中间有一次不安静就重数。
// now 和 pause 只是让测试能换成假的时钟、假的等待。返回说出去的那句话；等不到返回 timeout。
const waitQuiet = async (read, ms, { now = Date.now, pause = sleep } = {}) => {
  const t0 = now(); const end = t0 + Number(ms); let was = []; let calm = 0
  for (;;) {
    const v = await read().catch(() => null)
    if (QUIET(v)) { calm++ } else { calm = 0; was = [v && v.act !== '-' ? 'chief:' + v.act : ''].concat((v && v.others) || []).filter(Boolean) }
    if (calm >= 2) { return (was.length ? 'busy(' + was.join(',') + ')->' : '') + 'quiet ' + ((now() - t0) / 1000).toFixed(1) + 's' }
    if (now() > end) { return 'timeout' }
    await pause(1000)
  }
}
// wait-quiet 这一支的接线（测试用假的 evaluate、假的时钟驱动它，不连调试口——第 32 轮整改复查 N9）：读数是 evaluate(STATE)，毫秒数是命令行给的；
// 等不到时返回 4（命令那一支据此设退出码），否则返回说出去的那句话。
const waitQuietCommand = async (ms, { evaluate: ev = evaluate, now = Date.now, pause = sleep } = {}) => {
  const out = await waitQuiet(() => ev(STATE), Number(ms), { now, pause })
  return out === 'timeout' ? 4 : out
}

// 这串是送进页面里执行的：页面里没有下面这些名字，所以把两个函数的定义也带进去（只带调用的话页面上是 ReferenceError）。
const STATE = '(async () => { const CHIEF = ' + CHIEF + '; const OTHERS = ' + OTHERS + '; const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"state", payload:{since:0}})}); const j = await r.json(); if (!j.ok) throw new Error("state not ok"); const v = j.value; const chief = (' + CHIEF + ')(v); const sid = chief && chief.sessionId; return { chief: sid, turn: chief && chief.latestTurn, act: (v.activity || {})[sid] || "-", prev: String((chief && chief.preview) || "").slice(0, 200), paused: ((v.work && v.work.paused) || []).length, others: (' + OTHERS + ')(v) } })()'
const LAST = '(s) => { const b = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length && e.innerText.trim() === s); const e = b[b.length - 1]; if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 } }'
let out
try {
  if (cmd === 'state') out = await evaluate(STATE)
  else if (cmd === 'send') out = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"send", payload:{sessionId:' + JSON.stringify(a1) + ', text:' + JSON.stringify(a2) + '}})}); return (await r.text()).slice(0, 80) })()')
  else if (cmd === 'tail') out = await evaluate('document.body.innerText.slice(-' + Number(a1 || 800) + ')')
  else if (cmd === 'wait-text') {
    const t0 = Date.now(); const v = await poll('document.body.innerText.includes(' + JSON.stringify(a1) + ')', a2)
    out = v ? 'found ' + ((Date.now() - t0) / 1000).toFixed(1) + 's' : 'timeout'; if (!v) process.exitCode = 4
  } else if (cmd === 'count-text') out = String(await evaluate('document.body.innerText.split(' + JSON.stringify(a1) + ').length - 1'))
  else if (cmd === 'wait-text-count') {
    const t0 = Date.now()
    const v = await poll('document.body.innerText.split(' + JSON.stringify(a1) + ').length - 1 > ' + Number(a2), a3)
    out = v ? 'found ' + ((Date.now() - t0) / 1000).toFixed(1) + 's' : 'timeout'; if (!v) process.exitCode = 4
  } else if (cmd === 'wait-reply') {
    const t0 = Date.now()
    const v = await poll('(async () => { const v = await ' + STATE + '; return v.turn > ' + Number(a1) + ' && v.act === "-" ? v : null })()', a2)
    out = v ? JSON.stringify({ turn: v.turn, prev: v.prev, secs: Math.round((Date.now() - t0) / 1000) }) : 'timeout'; if (!v) process.exitCode = 4
  } else if (cmd === 'wait-idle') {
    // 引擎忙的时候页面里的 state 接口会慢好几秒，所以每次读都单独等；只在两次读数都空闲时才算空下来。
    const t0 = Date.now(); const end = Date.now() + Number(a1); let was = '-'; let calm = 0
    for (;;) {
      const v = await evaluate(STATE).catch(() => null)
      if (v && v.act === '-') { calm++ } else { calm = 0; if (v) was = v.act }
      if (calm >= 2) { out = (was === '-' ? 'idle ' : 'busy(' + was + ')->idle ') + ((Date.now() - t0) / 1000).toFixed(1) + 's'; break }
      if (Date.now() > end) { out = 'timeout'; process.exitCode = 4; break }
      await sleep(1000)
    }
  } else if (cmd === 'wait-quiet') {
    // 和 wait-idle 一样每次读单独等、连续两次都安静才算；读不到（引擎忙、刚被杀）当作不安静，不当作安静。循环在 waitQuiet 里、接线在 waitQuietCommand 里（测试用假读数驱动它们）。
    const r = await waitQuietCommand(a1); if (r === 4) { out = 'timeout'; process.exitCode = 4 } else out = r
  } else if (cmd === 'click-last') {
    const q = await evaluate('(' + LAST + ')(' + JSON.stringify(a1) + ')')
    if (!q) { out = 'not-found'; process.exitCode = 4 } else {
      await send('Page.bringToFront')
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: q.x, y: q.y, buttons: 0 }); await sleep(80)
      await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: q.x, y: q.y, button: 'left', buttons: 1, clickCount: 1 }); await sleep(80)
      await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: q.x, y: q.y, button: 'left', buttons: 0 })
      out = 'clicked'
    }
  } else if (cmd === 'dismiss') {
    out = 'nothing-to-dismiss'; const end = Date.now() + 20000
    while (Date.now() < end) {
      const did = await evaluate('(() => { const b = s => [...document.querySelectorAll("button")].find(e => e.getClientRects().length && e.innerText.trim() === s); if (b("Turn all off")) { b("Turn all off").click(); return "privacy-off" } if (b("Not now")) { b("Not now").click(); return "update-not-now" } return "" })()')
      if (did) { out = did; break }
      await sleep(1000)
    }
  } else if (cmd === 'pick-model') {
    // 等 Chief 出现（最多 a2 毫秒），再用 update-bot 给它选模型（和界面里点选是同一条产品通道；模型名 a1）。输出 Chief 的会话 id 或 timeout（退出码 4）
    const sid = await poll('(async () => { const v = await ' + STATE + '; return v.chief || null })()', Number(a2))
    if (!sid) { out = 'timeout'; process.exitCode = 4 } else {
      const r = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"update-bot", payload:{id:' + JSON.stringify(sid) + ', model:' + JSON.stringify(a1) + '}})}); return (await r.text()).slice(0, 120) })()')
      console.error('pick-model -> ' + r); out = sid
    }
  } else if (cmd === 'has-model') {
    // Chief 现在用的模型名（没有就空串）
    out = String(await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"state", payload:{since:0}})}); const j = await r.json(); const v = j.value || {}; const c = (v.bots || []).find(b => b.id === (v.mainBotIds || [])[0]); return (c && c.model) || "" })()'))
  } else if (cmd === 'set-key') {
  // 第 27 轮（K-049）：在 DS-Bot 自己的设置里粘 key。首屏 Open settings → Models → LiteLLM (local) → API key 里打 key、回车。key 只从文件读（a1），不进命令行、不打印。
  // 输出 {steps, saved, masked, first, secs}：steps = 每一步点到了什么（真鼠标）；saved = 界面上出现「Key set」；masked = 输入框打码显示了这把 key；
  // first = 关掉设置后首屏变成「Pick a model for me first」（不用重启）。找元素按看得见的文字，和 gh.mjs 同一种办法。
  const { readFileSync } = await import('node:fs')
  const key = readFileSync(a1, 'utf8').trim()
  const NL = String.fromCharCode(10)
  const textOf = () => evaluate('(() => document.body.innerText)()')
  const clickText = async (want) => { const p = await evaluate('(() => { const want = ' + JSON.stringify(want) + '; const seen = (el) => el.getClientRects().length > 0; const norm = (s) => s.split(new RegExp(String.fromCharCode(32) + "{2,}", "g")).join(" ").trim();' +
    ' const els = [...document.querySelectorAll("button,[role=button],[role=tab],[role=menuitem],a[href],label")].filter(seen);' +
    ' const text = (el) => norm(el.innerText || el.value || el.getAttribute("aria-label") || "");' +
    ' const same = els.filter((el) => text(el) === want); const part = same.length ? same : els.filter((el) => text(el).includes(want));' +
    ' if (!part.length) return null; part.sort((x, y) => { const a = x.getBoundingClientRect(); const b = y.getBoundingClientRect(); return (a.width * a.height) - (b.width * b.height) });' +
    ' const el = part[0]; el.scrollIntoView({ block: "center" }); const r = el.getBoundingClientRect(); return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), text: text(el).slice(0, 60) } })()')
    if (!p) return 'no:' + want
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: p.x, y: p.y, button: 'none' })
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: p.x, y: p.y, button: 'left', buttons: 1, clickCount: 1 })
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: p.x, y: p.y, button: 'left', buttons: 0, clickCount: 1 })
    await sleep(800)
    return 'ok:' + p.text
  }
  const pressEnter = async () => { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: String.fromCharCode(13), unmodifiedText: String.fromCharCode(13) }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 }) }
  const steps = []; const t0 = Date.now()
  if (/Open settings to set up a custom model/.test(await textOf())) steps.push(await clickText('Open settings to set up a custom model'))
  steps.push(await clickText('Models'))
  steps.push(await clickText('LiteLLM (local)'))
  const field = await evaluate('(() => { const f = [...document.querySelectorAll("input")].filter((i) => i.getClientRects().length > 0 && /Paste the API key/.test(i.placeholder || ""))[0]; if (!f) return null; f.scrollIntoView({ block: "center" }); f.focus(); return { placeholder: f.placeholder, type: f.type } })()')
  if (!field) { out = { steps, field: null }; process.exitCode = 4 } else {
    await send('Input.insertText', { text: key }); await sleep(300)
    const len = await evaluate('(() => document.activeElement && document.activeElement.value ? document.activeElement.value.length : 0)()')
    steps.push('typed:' + len)
    await pressEnter()
    const saved = Boolean(await poll('(() => /Key set/.test(document.body.innerText))()', Number(a2 || 20000)))
    const masked = await evaluate('(() => { const v = [...document.querySelectorAll("input")].map((i) => i.value).find((x) => x && x.length > 8 && /[^0-9a-zA-Z]/.test(x)); return v ? v.replace(/[0-9A-Za-z]/g, "x").length : 0 })()')
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 }); await sleep(600)
    const first = Boolean(await poll('(() => { const t = document.body.innerText; return /Pick a model for me first/.test(t) })()', Number(a2 || 20000)))
    out = { steps, saved, maskedLen: masked, first, secs: ((Date.now() - t0) / 1000).toFixed(1) }
  }
  } else if (cmd === 'first-screen') {
  // 第 27 轮：首屏是哪种样子。no-model = 「I don't have a model yet」；pick = 「Pick a model for me first」；ready = Chief 已开场（Chief of Staff）；
  // other:<前 60 字>。a1 = 最多等多少毫秒（默认 20000）：等到三种里的一种出现，或超时（超时就按当时的文字判）。
  const end = Date.now() + Number(a1 || 20000); let v = 'other:'
  for (;;) {
    const t = await evaluate('(() => document.body.innerText)()')
    if (/I don.t have a model yet/.test(t)) { v = 'no-model'; break }
    if (/Pick a model for me first/.test(t)) { v = 'pick'; break }
    if (/Chief of Staff/.test(t)) { v = 'ready'; break }
    v = 'other:' + t.replace(/\s+/g, ' ').slice(0, 60)
    if (Date.now() > end) break
    await sleep(300)
  }
  out = v
  } else if (cmd === 'open-chat') {
  // 第 27 轮：从设置回到 Chief 的聊天。先试 Escape，再点侧栏里的 Chief。输出 back 或 not-found（退出码 4）。
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 })
  await sleep(500)
  const has = await evaluate('(() => { const t = document.body.innerText; return /Pick a model for me first|I don.t have a model yet|Message Chief/.test(t) })()')
  out = has ? 'back' : 'not-found'
  if (!has) process.exitCode = 4
  } else if (cmd === 'close') { await send('Browser.close'); await sleep(1000); out = 'Browser.close sent' }
  else { out = 'unknown command'; process.exitCode = 2 }
} catch (e) { console.log('ERR ' + String(e && e.message ? e.message : e).slice(0, 200)); process.exit(3) }
if (out !== undefined && out !== null) console.log(typeof out === 'string' ? out : JSON.stringify(out))
ws.close(); process.exit(process.exitCode || 0)
