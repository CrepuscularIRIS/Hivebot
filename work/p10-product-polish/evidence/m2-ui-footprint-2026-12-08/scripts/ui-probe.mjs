// CDP 小工具（Node 22 自带 WebSocket）。用法：
//   node ui-probe.mjs <端口> eval '<js 表达式>'
//   node ui-probe.mjs <端口> shot <输出 png>
//   node ui-probe.mjs <端口> click <css 选择器> [文本片段]     真鼠标事件点第一个可见的元素
//   node ui-probe.mjs <端口> wait <js 布尔表达式> [毫秒]
import { writeFileSync } from 'node:fs'
const [port, cmd, a1, a2] = process.argv.slice(2)
// 每条命令都带时限（默认 20 秒）：页面被挂起时 Page.captureScreenshot 会一直不回，命令就卡死在那里（第 29 轮返修，实走时卡了 9 分钟）。
const DEADLINE = Number(process.env.UI_PROBE_TIMEOUT_MS || 20000)
setTimeout(() => { console.error('ui-probe：' + DEADLINE + ' 毫秒内没等到页面的应答（' + [cmd, a1].filter(Boolean).join(' ').slice(0, 60) + '）'); process.exit(3) }, DEADLINE).unref()
let pages
try { pages = await (await fetch('http://127.0.0.1:' + port + '/json/list', { signal: AbortSignal.timeout(DEADLINE) })).json() }
catch (e) { console.error('ui-probe：连不上调试口 ' + port + '——应用没起来，或者已经退出了（' + String(e.cause?.code ?? e.name) + '）'); process.exit(3) }
const page = pages.filter(p => p.type === 'page' && /^http:\/\/127\.0\.0\.1/.test(p.url)).sort((x, y) => y.id.localeCompare(x.id))[0] ?? pages.find(p => p.type === 'page')
if (!page) { console.error('no page'); process.exit(2) }
const ws = new WebSocket(page.webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws')) })
let id = 0; const pending = new Map()
ws.onmessage = ev => { const m = JSON.parse(ev.data); const h = pending.get(m.id); if (h) { pending.delete(m.id); h(m) } }
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, m => m.error ? rej(new Error(method + ' ' + JSON.stringify(m.error))) : res(m.result)); ws.send(JSON.stringify({ id: i, method, params })) })
const within = (p, ms = DEADLINE) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('page did not answer within ' + ms + ' ms')), ms))])
const evaluate = async expression => within((async () => { const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error('js: ' + (r.exceptionDetails.exception?.description ?? JSON.stringify(r.exceptionDetails)).slice(0, 400)); return r.result.value })())
const FINDER = (sel, text) => '(() => { const all = [...document.querySelectorAll(' + JSON.stringify(sel) + ')].filter(e => e.getClientRects().length > 0); const want = ' + JSON.stringify(text ?? '') + '; const label = e => (e.innerText || e.getAttribute("aria-label") || "").trim(); const hit = want === "" ? all[0] : (all.find(e => label(e) === want) ?? all.find(e => label(e).includes(want))); if (!hit) return null; hit.scrollIntoView({ block: "center" }); const r = hit.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, text: label(hit).replace(/\\s+/g, " ").slice(0, 100) } })()'
const find = (sel, text) => evaluate(FINDER(sel, text))
const click = async (sel, text) => { const r = await find(sel, text); if (!r) throw new Error('not visible: ' + sel + ' ' + (text ?? '')); await send('Page.bringToFront'); await new Promise(r => setTimeout(r, 200)); const p = { x: r.x, y: r.y }; await send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...p, buttons: 0 }); await new Promise(r => setTimeout(r, 80)); await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...p, button: 'left', buttons: 1, clickCount: 1 }); await new Promise(r => setTimeout(r, 80)); await send('Input.dispatchMouseEvent', { type: 'mouseReleased', ...p, button: 'left', buttons: 0, clickCount: 1 }); return r.text }
let out
if (cmd === 'eval') out = await evaluate(a1)
else if (cmd === 'shot') { const r = await within(send('Page.captureScreenshot', { format: 'png' })); writeFileSync(a1, Buffer.from(r.data, 'base64')); out = a1 }
else if (cmd === 'click') out = await click(a1, a2 === '' ? undefined : a2)
else if (cmd === 'xy') { const q = { x: Number(a1), y: Number(a2) }; await send('Page.bringToFront'); await send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...q, buttons: 0 }); await new Promise(r => setTimeout(r, 80)); await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...q, button: 'left', buttons: 1, clickCount: 1 }); await new Promise(r => setTimeout(r, 80)); await send('Input.dispatchMouseEvent', { type: 'mouseReleased', ...q, button: 'left', buttons: 0, clickCount: 1 }); out = 'clicked ' + a1 + ',' + a2 }
else if (cmd === 'wait') { const limit = Number(a2 || 20000); const end = Date.now() + limit; out = false; while (Date.now() < end) { if (await evaluate(a1)) { out = true; break } await new Promise(r => setTimeout(r, 300)) } }
else throw new Error('usage')
console.log(typeof out === 'string' ? out : JSON.stringify(out))
ws.close()
process.exit(0)
