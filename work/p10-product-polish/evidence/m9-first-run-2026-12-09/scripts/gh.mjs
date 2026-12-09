// gh.mjs —— 「通用手」：经 CDP 在 DS-Bot 的窗口里看文字、真鼠标点按钮、往输入框打字、按键、截图。
// 不认得任何具体界面：只按「看得见的文字」找元素，所以适合走没走过的界面（比如 DS-Bot 自己的设置窗口）。
// 用法：node gh.mjs <CDP 端口> <命令> [参数…]        <页> 写 - 表示所有窗口页，或写地址里的一段文字
//   pages                          列出窗口页（标题 | 地址）
//   text <页> [最多字符数=3000]       页面上的文字（只读）
//   click <页> <文字>                真鼠标点一个可点的东西：先找文字完全相同的，找不到再找包含这段文字的；只点看得见的
//   type <页> <怎么找> <文字|@文件>   往输入框里打字：<怎么找> = placeholder=… | label=… | css=… | focused；
//                                   文字写成 @文件 就从文件读（打 key 这类不该出现在命令行里的内容）
//   key <页> <按键> [ctrl|shift|alt…]   按一个键：Enter、Escape、Tab、Backspace、a…
//   shot <页> <文件.png>            截当前窗口
//   eval <页> <表达式>              在页面里求值（排障用）
//   close                          Browser.close（等同托盘菜单的 Quit DS Bot）
// 找不到要点的文字或输入框时退出码 3；页面里出错 4；用法不对 2。一行输出一个 JSON。
import { readFileSync, writeFileSync } from 'node:fs'
const [port, cmd, a1, a2, a3] = process.argv.slice(2)
const J = async (u) => (await fetch(u)).json()
const pages = async () => { try { return (await J('http://127.0.0.1:' + port + '/json/list')).filter((t) => t.type === 'page') } catch { return [] } }
async function connect(t) {
  const ws = new WebSocket(t.webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws ' + t.url.slice(0, 60))) })
  let id = 0; const pending = new Map()
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } }
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
    if (r.error) throw new Error(r.error.message)
    if (r.result.exceptionDetails) throw new Error((r.result.exceptionDetails.exception && r.result.exceptionDetails.exception.description) || JSON.stringify(r.result.exceptionDetails).slice(0, 300))
    return r.result.result.value
  }
  return { send, evaluate, close: () => ws.close() }
}
const out = (o) => console.log(JSON.stringify(o))
// 页面里的辅助函数：找元素。页面表达式里不写反斜杠。
const NORM = '(s) => ((s || "").split(new RegExp("[ " + String.fromCharCode(9) + String.fromCharCode(10) + String.fromCharCode(13) + "]{2,}", "g")).join(" ").trim())'
const VISIBLE = '(el) => { const r = el.getBoundingClientRect(); const st = getComputedStyle(el); return r.width > 0 && r.height > 0 && st.visibility !== "hidden" && st.display !== "none" }'
const FIND_CLICK = (want) => '(() => { const want = ' + JSON.stringify(want) + '; const norm = ' + NORM + '; const visible = ' + VISIBLE + ';'
  + ' const els = [...document.querySelectorAll("button,[role=button],a[href],[role=menuitem],[role=option],[role=tab],[role=switch],[role=checkbox],[role=radio],summary,input[type=button],input[type=submit],label")].filter(visible);'
  + ' const text = (el) => norm(el.innerText || el.value || el.getAttribute("aria-label") || el.getAttribute("title") || "");'
  + ' const same = els.filter((el) => text(el) === want); const part = same.length ? same : els.filter((el) => text(el).includes(want));'
  + ' if (!part.length) return { none: want };'
  + ' const area = (el) => { const r = el.getBoundingClientRect(); return r.width * r.height };'
  + ' part.sort((x, y) => area(x) - area(y));'
  + ' const el = part[0]; el.scrollIntoView({ block: "center", inline: "center" }); const r = el.getBoundingClientRect();'
  + ' return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), text: text(el).slice(0, 80), tag: el.tagName } })()'
const FIND_FIELD = (how) => '(() => { const how = ' + JSON.stringify(how) + '; const norm = ' + NORM + '; const visible = ' + VISIBLE + ';'
  + ' const fields = [...document.querySelectorAll("input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]):not([type=file]),textarea,[contenteditable=true]")].filter(visible);'
  + ' let el; const v = how.slice(how.indexOf("=") + 1);'
  + ' if (how === "focused") el = document.activeElement;'
  + ' else if (how.startsWith("css=")) el = fields.filter((f) => f.matches(v))[0];'
  + ' else if (how.startsWith("placeholder=")) el = fields.filter((f) => (f.getAttribute("placeholder") || "").includes(v))[0];'
  + ' else if (how.startsWith("label=")) el = fields.filter((f) => { const lab = f.labels && f.labels[0]; const box = f.closest("label"); return (lab && norm(lab.innerText).includes(v)) || (box && norm(box.innerText).includes(v)) || norm(f.getAttribute("aria-label") || "").includes(v) })[0];'
  + ' if (!el) return { none: how, fields: fields.map((f) => (f.tagName + ":" + (f.getAttribute("placeholder") || f.getAttribute("aria-label") || f.type || "")).slice(0, 40)).slice(0, 12) };'
  + ' el.scrollIntoView({ block: "center" }); el.focus(); return { ok: el.tagName, placeholder: (el.getAttribute("placeholder") || "").slice(0, 50) } })()'
const FIELD_LEN = '(() => { const el = document.activeElement; return String(el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" ? el.value : el.innerText || "")).length })()'
const KEYS = { Enter: [13, 'Enter', String.fromCharCode(13)], Tab: [9, 'Tab'], Escape: [27, 'Escape'], Backspace: [8, 'Backspace'], Delete: [46, 'Delete'], ArrowDown: [40, 'ArrowDown'], ArrowUp: [38, 'ArrowUp'], Space: [32, 'Space', ' '] }
const MOD = { alt: 1, ctrl: 2, control: 2, meta: 4, shift: 8 }
const pick = (list) => (a1 === '-' ? list : list.filter((t) => t.url.includes(a1)))
let code = 0
if (cmd === 'pages') { const ps = await pages(); for (const t of ps) out({ title: t.title.slice(0, 50), url: t.url.slice(0, 90) }); if (!ps.length) code = 3 }
else if (cmd === 'close') {
  const v = await J('http://127.0.0.1:' + port + '/json/version'); const ws = new WebSocket(v.webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('browser ws')) })
  ws.send(JSON.stringify({ id: 1, method: 'Browser.close' })); await new Promise((r) => setTimeout(r, 1500)); out({ close: 'sent' })
}
else if (cmd === 'text' || cmd === 'click' || cmd === 'type' || cmd === 'key' || cmd === 'shot' || cmd === 'eval') {
  const ts = pick(await pages())
  if (!ts.length) { out({ none: 'no page matching ' + a1 }); process.exit(3) }
  for (const t of ts) {
    const tag = t.title.slice(0, 40) + ' | ' + t.url.slice(0, 50)
    try {
      if (cmd === 'text') {
        const c = await connect(t)
        const s = await c.evaluate('(() => { const NL = String.fromCharCode(10); const t = document.body ? document.body.innerText : ""; return t.split(NL + NL).join(NL).slice(0, ' + Number(a2 || 3000) + ') })()')
        c.close(); console.log('[' + tag + '] ' + s)
      } else if (cmd === 'eval') {
        const c = await connect(t); const v = await c.evaluate(a2); c.close(); console.log('[' + tag + '] ' + (typeof v === 'string' ? v : JSON.stringify(v)))
      } else if (cmd === 'click') {
        const c = await connect(t); const p = await c.evaluate(FIND_CLICK(a2))
        if (p.none !== undefined) { c.close(); out({ page: tag, noMatch: p.none }); code = 3; continue }
        await c.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: p.x, y: p.y, button: 'none' })
        await c.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: p.x, y: p.y, button: 'left', buttons: 1, clickCount: 1 })
        await c.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: p.x, y: p.y, button: 'left', buttons: 0, clickCount: 1 })
        c.close(); out({ page: tag, clicked: p.text, at: [p.x, p.y], tag: p.tag })
      } else if (cmd === 'type') {
        const text = a3 !== undefined && a3.startsWith('@') ? readFileSync(a3.slice(1), 'utf8').trim() : a3   // @文件：从文件读
        const c = await connect(t); const f = await c.evaluate(FIND_FIELD(a2))
        if (f.none !== undefined) { c.close(); out({ page: tag, noField: f.none, fields: f.fields }); code = 3; continue }
        await c.send('Input.insertText', { text })
        if ((await c.evaluate(FIELD_LEN)) === 0) await c.evaluate('document.execCommand("insertText", false, ' + JSON.stringify(text) + ')')
        const len = await c.evaluate(FIELD_LEN)
        c.close(); out({ page: tag, field: f.ok, placeholder: f.placeholder, typedChars: len, wantedChars: [...text].length })
      } else if (cmd === 'key') {
        const k = KEYS[a2] || [a2.length === 1 ? a2.toUpperCase().charCodeAt(0) : 0, a2, a2.length === 1 ? a2 : undefined]
        const modifiers = (a3 || '').split(',').reduce((m, s) => m | (MOD[s.trim()] || 0), 0)
        const c = await connect(t)
        const base = { key: a2, code: k[1], windowsVirtualKeyCode: k[0], nativeVirtualKeyCode: k[0], modifiers }
        await c.send('Input.dispatchKeyEvent', { type: k[2] !== undefined ? 'keyDown' : 'rawKeyDown', ...base, ...(k[2] !== undefined ? { text: k[2], unmodifiedText: k[2] } : {}) })
        await c.send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })
        c.close(); out({ page: tag, key: a2, modifiers })
      } else if (cmd === 'shot') {
        const c = await connect(t); const r = await c.send('Page.captureScreenshot', { format: 'png' }); c.close()
        writeFileSync(a2, Buffer.from(r.result.data, 'base64')); out({ page: tag, file: a2 })
      }
    } catch (e) { console.log('[' + tag + '] ERROR ' + String(e.message).slice(0, 200)); code = 4 }
  }
} else { console.log('usage: pages | text <页> [n] | click <页> <文字> | type <页> <怎么找> <文字|@文件> | key <页> <键> | shot <页> <文件> | eval <页> <表达式> | close'); code = 2 }
setTimeout(() => process.exit(code), 200)
