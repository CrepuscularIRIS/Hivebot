#!/usr/bin/env node
// mp-hands.mjs：AC-1 主路径判据的「测试员的手」——经 CDP 在 DS-Bot 的团队窗口页里照文档做使用者要做的事。
// 只做课堂文档（work/p10-product-polish/classroom/START-HERE.md 第 2 节）让使用者做的操作，界面怎么走按 DS-Bot 0.4.7 实际的样子。
// 用法：node mp-hands.mjs <CDP 端口> <命令> [参数…]
//   ready [毫秒=60000]                  等团队窗口页出现；回 {title,pick,update,privacy,textlen}
//   dismiss                             更新框点 Not now、隐私框点 Turn all off（有才点）
//   newbot <名字> <职责> [毫秒=30000]     New… → Create new Bot → 填名字 → Create → 在它的设置里把「职责」填进 Instructions
//   newgroup <成员1> <成员2> [毫秒=30000] New… → Create group chat → 选成员 → Create group chat（输入框留空）
//                                         回 {ok, title, titleMs, titleSeen, row, …}；title 要等到窗口标题就是新群才有，等不到是空的
//   send <提及> <全文> [毫秒=15000]       在当前群的输入框里输入 @ → 成员选择器里选「提及」→ 接着输入全文 → 发送
//   page [最多字符数=1500]               当前页的文字
//   settle [毫秒=300000]                等到连着 8 秒没有「Stop generating」、侧栏也没有 Working / On it；回 {ok,settledMs}
//   close                               Browser.close（等同托盘菜单的 Quit DS Bot）
// 输出一行 JSON；出错时 exit 4。页面里打字用 document.execCommand("insertText")（成员选择器只认真输入事件）。
const [port, cmd, a1, a2, a3] = process.argv.slice(2)
const J = async (u) => (await fetch(u)).json()
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
// 建群后等窗口标题切到新群的那一小段在 mp-title.mjs 里（能用假的标题序列测：scripts/tests/mp_group_title_test.py）
import { settleTitle } from './mp-title.mjs'
// 应用还没把调试口开出来时 fetch 会直接抛——这时要回空列表让调用方接着等，不能当成出错
const pages = async () => { try { return (await J('http://127.0.0.1:' + port + '/json/list')).filter((t) => t.type === 'page' && t.url.indexOf('http://127.0.0.1') === 0) } catch (e) { return [] } }
let s, target
async function open() {
  const ts = await pages()
  if (!ts.length) return false
  target = ts[0]
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws ' + target.url)) })
  let id = 0
  const pending = new Map()
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } }
  s = { send: (method, params) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params: params || {} })) }), close: () => ws.close() }
  return true
}
async function ev(expression) {
  const r = await s.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  if (r.error) throw new Error(r.error.message)
  if (r.result.exceptionDetails) throw new Error('page: ' + ((r.result.exceptionDetails.exception && r.result.exceptionDetails.exception.description) || JSON.stringify(r.result.exceptionDetails).slice(0, 300)))
  return r.result.result.value
}
async function waitFor(src, ms) {
  const t0 = Date.now()
  while (Date.now() - t0 < ms) {
    if (await ev(src)) return Date.now() - t0
    await sleep(150)
  }
  return -1
}
// 页面里的辅助函数：按版本号 v 只装一次——改了这里的函数就把版本号加一，否则页面里还是旧的一套（H 是一行字符串，里面不能写 // 注释）。不写反斜杠：换行用 String.fromCharCode(10)。
const H = '(() => { if (window.__mp && window.__mp.v === 4) return "ok"; const NL = String.fromCharCode(10); const wsRe = new RegExp("[ " + String.fromCharCode(9) + NL + String.fromCharCode(13) + "]+", "g"); const norm = (s) => (s || "").split(wsRe).join(" ").trim(); const vis = (el) => !!el && el.getClientRects().length > 0; const all = (sel) => [...document.querySelectorAll(sel)].filter(vis); const btn = (want, exact) => all("button,[role=button],[role=menuitem],[role=option]").find((b) => { const al = norm(b.getAttribute("aria-label") || ""); const it = norm(b.innerText || ""); return exact ? (al === want || it === want) : (al.indexOf(want) >= 0 || it.indexOf(want) >= 0); }); const click = (want, exact) => { const b = btn(want, exact); if (!b) return false; b.click(); return true; }; const text = () => (document.body ? document.body.innerText : ""); const rows = () => all("button[data-session-id],button[data-bot-id],button.bt-row[aria-label],button[aria-label^=You]").map((b) => ({ id: b.getAttribute("data-session-id") || b.getAttribute("data-bot-id"), label: norm(b.getAttribute("aria-label") || ""), text: norm(b.innerText).slice(0, 90) })); const composer = () => all("textarea").find((t) => ((t.getAttribute("placeholder") || "") + (t.getAttribute("aria-label") || "")).indexOf("Message You") === 0); const setTa = (t, v) => { Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set.call(t, v); t.dispatchEvent(new Event("input", { bubbles: true })); }; const type = (t, str) => { t.focus(); try { t.setSelectionRange(t.value.length, t.value.length); } catch (e) {} return document.execCommand("insertText", false, str); }; window.__mp = { v: 4, norm, vis, all, btn, click, text, rows, composer, setTa, type }; return "ok"; })()'
const out = (o) => console.log(JSON.stringify(o))
try {
  if (cmd === 'close') {
    const v = await J('http://127.0.0.1:' + port + '/json/version')
    const ws = new WebSocket(v.webSocketDebuggerUrl)
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('browser ws')) })
    ws.send(JSON.stringify({ id: 1, method: 'Browser.close' }))
    await sleep(800)
    out({ ok: true, closed: true })
    process.exit(0)
  }
  if (cmd === 'ready') {
    const t0 = Date.now()
    while (!(await open())) { if (Date.now() - t0 > Number(a1 || 60000)) { out({ ok: false, why: 'no team page' }); process.exit(4) } await sleep(500) }
    await ev(H)
    const v = await ev('(() => { const m = window.__mp; const t = m.text(); return { title: document.title, pick: t.indexOf("Pick a model for me first") >= 0, update: !!m.btn("is out", false), privacy: !!m.btn("Turn all off", true), textlen: t.length }; })()')
    out(Object.assign({ ok: true, waitMs: Date.now() - t0 }, v))
  } else if (cmd === 'dismiss') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const v = await ev('(() => { const m = window.__mp; const a = m.click("Not now", true); const b = m.click("Turn all off", true); return { notNow: a, turnAllOff: b }; })()')
    out(Object.assign({ ok: true }, v))
  } else if (cmd === 'newbot') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const ms = Number(a3 || 30000)
    const o = { ok: false, name: a1 }
    if (!(await ev('window.__mp.click("New…", true)'))) { o.why = 'New… button not found'; out(o); process.exit(4) }
    o.menuMs = await waitFor('!!window.__mp.btn("Create new Bot", true)', 5000); if (o.menuMs < 0) { o.why = 'Create new Bot not in menu'; out(o); process.exit(4) }
    await ev('window.__mp.click("Create new Bot", true)')
    // 找到建 Bot 表单里空的名字框就给它做个记号——上一屏（别的 Bot 的设置页）也有一个 Name 框，不能靠「第一个」
    o.formMs = await waitFor('(() => { const m = window.__mp; const i = m.all("input").find((x) => !x.value && !x.hasAttribute("data-mp-name") && ((x.getAttribute("placeholder") || "") === "New Bot" || (x.getAttribute("aria-label") || "") === "Name")); if (i) i.setAttribute("data-mp-name", "1"); return !!i; })()', 5000); if (o.formMs < 0) { o.why = 'create form name input not found'; out(o); process.exit(4) }
    o.typed = await ev('window.__mp.type(window.__mp.all("input[data-mp-name]").pop(), ' + JSON.stringify(a1) + ')')
    o.nameValue = await ev('window.__mp.all("input[data-mp-name]").pop().value')
    if (o.nameValue !== a1) { o.why = 'name field did not take the name'; out(o); process.exit(4) }
    const tCreate = Date.now()
    if (!(await ev('window.__mp.click("Create", true)'))) { o.why = 'Create button not found'; out(o); process.exit(4) }
    o.sidebarMs = await waitFor('window.__mp.rows().some((r) => r.text.indexOf(' + JSON.stringify(a1) + ') === 0)', ms)
    if (o.sidebarMs < 0) { o.why = 'sidebar row for the new Bot not seen'; o.createMs = Date.now() - tCreate; out(o); process.exit(4) }
    o.createMs = Date.now() - tCreate
    o.settingsMs = await waitFor('!!window.__mp.all("textarea[aria-label=Instructions]")[0]', 8000)
    if (o.settingsMs < 0) { o.why = 'settings form (Instructions) not shown after Create'; out(o); process.exit(4) }
const DUTY_EXPR = "(async () => { const r = await fetch(\"/api/bot\", { method: \"POST\", headers: { \"content-type\": \"application/json\" }, body: JSON.stringify({ endpoint: \"state\", payload: { since: 0 } }) }); const j = await r.json(); const v = j.value || {}; const list = v.bots || v.members || []; const me = (Array.isArray(list) ? list : Object.values(list)).find((b) => b && b.name === NAME_PLACEHOLDER); return me ? String(me.instructions || \"\") : null })()"
    await ev('(() => { const m = window.__mp; const t = m.all("textarea[aria-label=Instructions]")[0]; t.focus(); m.setTa(t, ' + JSON.stringify(a2) + '); t.dispatchEvent(new Event("change", { bubbles: true })); t.blur(); })()')
    // 第 27 轮（K-049/K-052）：不再等「Profile updated」提示条来确认职责存下了。0.4.7 上它是当场的提示条；0.4.9 上那一行出现在 Bot
    // 自己的聊天里，不在当前页。两种版本都改成读状态核对：/api/bot state 里这个 Bot 的 instructions 就是刚填的那句。
    const duty = async () => ev(DUTY_EXPR.replace('NAME_PLACEHOLDER', JSON.stringify(a1)))
    o.dutyMs = -1
    for (let i = 0; i < ms / 300; i++) { const d = await duty(); if (d === a2) { o.dutyMs = i * 300; break } await sleep(300) }
    if (o.dutyMs < 0) { o.duty = String(await duty()).slice(0, 120); o.why = 'instructions not saved in state after setting them'; out(o); process.exit(4) }
    o.instructions = a2
    o.row = await ev('JSON.stringify(window.__mp.rows().find((r) => r.text.indexOf(' + JSON.stringify(a1) + ') === 0))')
    o.ok = true
    out(o)
  } else if (cmd === 'newgroup') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const ms = Number(a3 || 30000)
    const o = { ok: false, members: [a1, a2], chips: {} }
    if (!(await ev('window.__mp.click("New…", true)'))) { o.why = 'New… button not found'; out(o); process.exit(4) }
    if ((await waitFor('!!window.__mp.btn("Create group chat", true)', 5000)) < 0) { o.why = 'Create group chat not in menu'; out(o); process.exit(4) }
    await ev('window.__mp.click("Create group chat", true)')
    if ((await waitFor('!!window.__mp.btn("Remove ", false)', 3000) < 0) && (await waitFor('window.__mp.all("[role=option]").length > 0', 5000)) < 0) { o.why = 'group dialog not shown'; out(o); process.exit(4) }
    for (const m of [a1, a2]) {
      const has = '!!window.__mp.btn("Remove ' + m + '", true)'
      if (await ev(has)) { o.chips[m] = 'already'; continue }
      await ev('(() => { const m = window.__mp; const o = m.all("[role=option]").find((x) => m.norm(x.innerText).indexOf(' + JSON.stringify(m) + ') === 0); if (o) o.click(); return !!o; })()')
      o.chips[m] = await waitFor(has, 5000) >= 0 ? 'added' : 'MISSING'
    }
    o.draft = await ev('(() => { const t = window.__mp.all("textarea").find((x) => (x.getAttribute("aria-label") || "").indexOf("Message ") === 0 && x.getAttribute("aria-label").indexOf("Message You") !== 0); return t ? t.value : "(none)"; })()')
    if (o.chips[a1] === 'MISSING' || o.chips[a2] === 'MISSING') { o.why = 'member chip missing'; out(o); process.exit(4) }
    if (o.draft !== '') { o.why = 'draft box is not empty'; out(o); process.exit(4) }
    o.enabled = await ev('(() => { const b = window.__mp.btn("Create group chat", true); return b ? !b.disabled : false; })()')
    if (!o.enabled) { o.why = 'Create group chat button disabled'; out(o); process.exit(4) }
    const t0 = Date.now()
    await ev('window.__mp.click("Create group chat", true)')
    o.groupMs = await waitFor('window.__mp.rows().some((r) => r.text.indexOf("You, ") === 0 && r.text.indexOf(' + JSON.stringify(a1) + ') > 0 && r.text.indexOf(' + JSON.stringify(a2) + ') > 0)', ms)
    if (o.groupMs < 0) { o.why = 'group row not in sidebar'; out(o); process.exit(4) }
    o.row = await ev('JSON.stringify(window.__mp.rows().find((r) => r.text.indexOf("You, ") === 0))')
    // 行一出来就读标题，读到的是上一个会话的（窗口切得慢时）——2026-12-10 第 35 轮第二次重跑，3 遍里 2 遍读成了成员自己的名字，
    // 会话证据脚本跟着认错了群（K-068）。现在等到标题就是新群为止；等不到 title 留空、titleSeen 记读到的。
    const st = await settleTitle(() => ev('document.title'), [a1, a2], Math.max(0, ms - (Date.now() - t0)))
    o.title = st.title
    o.titleMs = st.titleMs
    if (!st.title) { o.titleSeen = st.seen; o.why = 'window title is not the new group' }
    o.ok = true
    out(o)
  } else if (cmd === 'send') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const ms = Number(a3 || 15000)
    const o = { ok: false, mention: a1 }
    o.composer = await waitFor('!!window.__mp.composer()', 5000)
    if (o.composer < 0) { o.why = 'group composer not found (is the group chat open?)'; out(o); process.exit(4) }
    o.at = await ev('window.__mp.type(window.__mp.composer(), "@")')
    o.pickerMs = await waitFor('!!window.__mp.all("[role=option]").find((x) => window.__mp.norm(x.innerText).indexOf(' + JSON.stringify(a1) + ') === 0)', ms)
    if (o.pickerMs < 0) { o.why = 'member picker did not show ' + a1; o.value = await ev('window.__mp.composer().value'); out(o); process.exit(4) }
    await ev('(() => { const m = window.__mp; const o = m.all("[role=option]").find((x) => m.norm(x.innerText).indexOf(' + JSON.stringify(a1) + ') === 0); o.click(); })()')
    o.mentionMs = await waitFor('window.__mp.composer().value.indexOf("@' + a1 + '") === 0', 5000)
    if (o.mentionMs < 0) { o.why = 'mention not inserted'; o.value = await ev('window.__mp.composer().value'); out(o); process.exit(4) }
    o.body = await ev('window.__mp.type(window.__mp.composer(), ' + JSON.stringify(a2) + ')')
    o.value = await ev('window.__mp.composer().value')
    if (o.value.indexOf('@' + a1) !== 0 || o.value.indexOf(a2) < 0) { o.why = 'composer text is not mention + task'; out(o); process.exit(4) }
    // 有人正在回话时发送键会被「Stop generating」顶掉（刚建好群时 Chief 先打招呼）——等人打完招呼、发送键回来再点
    o.sendBtnMs = await waitFor('(() => { const b = window.__mp.btn("Send message", true); return !!b && !b.disabled; })()', ms)
    if (o.sendBtnMs < 0) { o.why = 'Send message button missing or disabled'; o.stopped = await ev('!!window.__mp.btn("Stop generating", true)'); out(o); process.exit(4) }
    o.valueAtSend = await ev('window.__mp.composer().value')
    if (o.valueAtSend !== o.value) { o.why = 'composer text changed while waiting for the send button'; out(o); process.exit(4) }
    o.sendBtn = await ev('(() => { window.__mp.btn("Send message", true).click(); return true; })()')
    o.clearedMs = await waitFor('window.__mp.composer().value === ""', 5000)
    if (o.clearedMs < 0) { o.why = 'composer not cleared after send'; out(o); process.exit(4) }
    o.ok = true
    o.sentAt = new Date().toTimeString().slice(0, 8)
    out(o)
  } else if (cmd === 'page') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const t = await ev('window.__mp.text()')
    console.log(t.split(String.fromCharCode(10) + String.fromCharCode(10)).join(String.fromCharCode(10)).slice(0, Number(a1 || 1500)))
  } else if (cmd === 'settle') {
    await open() || (() => { throw new Error('no page') })(); await ev(H)
    const ms = Number(a1 || 300000)
    const t0 = Date.now()
    let calmSince = -1
    const probe = '(() => { const m = window.__mp; const busy = !!m.btn("Stop generating", true) || m.rows().some((r) => r.label.indexOf(", Working") > 0 || r.label.indexOf("On it") > 0); return busy; })()'
    while (Date.now() - t0 < ms) {
      const busy = await ev(probe)
      if (!busy) { if (calmSince < 0) calmSince = Date.now() - t0; if (Date.now() - t0 - calmSince >= 8000) break } else calmSince = -1
      await sleep(500)
    }
    out({ ok: calmSince >= 0, settledMs: calmSince >= 0 ? Date.now() - t0 : -1, waitMs: Date.now() - t0 })
    if (!(calmSince >= 0)) process.exitCode = 4
  } else if (cmd === 'usage' || !cmd) {
    console.log('usage: ready | dismiss | newbot <名字> <职责> | newgroup <成员1> <成员2> | send <提及> <全文> | page | settle | close')
    process.exitCode = 2
  } else { console.log('unknown command ' + cmd); process.exitCode = 2 }
} catch (e) { out({ ok: false, error: String(e && e.message || e) }); process.exitCode = 4 }
process.exit(process.exitCode || 0)
