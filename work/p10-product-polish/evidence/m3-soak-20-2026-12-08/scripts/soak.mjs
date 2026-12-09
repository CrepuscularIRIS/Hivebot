#!/usr/bin/env node
// soak.mjs —— AC-5「连续 20 个主路径单元不卡死、不丢状态」的无界面驱动（2026-12-08 第 10 轮）。
// 一个主路径单元 = 向 Chief 发一句话 → Chief 派给 worker → worker 把结果文件写进团队工作区 → Chief 空下来。
// 中途安排：3 次会话段轮转（/new-part，其中 1 次在重启和崩溃之后——走查 K-023 说的「被反复重启的 home 上轮转被拒」）；
// 1 次正常退出（给 engine-host.mjs 发 SIGTERM = 用户退出应用）；2 次引擎崩溃（SIGKILL 引擎进程）。
// 每次重启后看：暂停的委派能不能点 Continue（resume-work）、活丢没丢、之前的文件还在不在、Bot 名单有没有变、插件绑得对不对。
// 用法：node soak.mjs --home <home> --app <resources/app> --node <node> --launcher <engine-host.mjs> --url-file <路径>
//                      --out <目录> --state-dir <插件库目录> [--units 20] [--fast]
// --fast：3 个单元的小跑（轮转、正常退出、崩溃各来一次），先把脚本本身调通。
// 退出码：0 = 判据全过；1 = 有不过的；2 = 用法错或引擎起不来。最后一行 RESULT: PASS / FAIL (n)。
// 结束时不停引擎（地址在 --url-file 里，调用方接着跑 health-check），launcher 的 pid 写进 <out>/launcher.pid（setsid 后它就是进程组号）。
import { spawn, execFileSync } from 'node:child_process'
import { closeSync, existsSync, mkdirSync, openSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import path from 'node:path'

const argv = process.argv.slice(2)
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d }
const HOME = opt('--home'), APP = opt('--app'), NODE_BIN = opt('--node'), LAUNCHER = opt('--launcher')
const URLF = opt('--url-file'), OUT = opt('--out'), STATEDIR = opt('--state-dir')
const FAST = argv.includes('--fast')
const UNITS = Number(opt('--units', FAST ? '3' : '20'))
if (!HOME || !APP || !NODE_BIN || !LAUNCHER || !URLF || !OUT || !STATEDIR || !Number.isInteger(UNITS) || UNITS < 3) {
  console.error('usage: soak.mjs --home <home> --app <resources/app> --node <node> --launcher <engine-host.mjs> --url-file <path> --out <dir> --state-dir <dir> [--units 20] [--fast]')
  process.exit(2)
}
mkdirSync(OUT, { recursive: true })
// 中途事件表（按单元号）。--fast 是缩小版。
const PLAN = FAST ? { rotateAfter: [1, 3], gracefulAt: [2], crashAt: [3] } : { rotateAfter: [7, 14, 20], gracefulAt: [11], crashAt: [15, 16] }
const WS = path.join(HOME, '.ds-bot', 'bot', 'workspace')
const LOCK = path.join(HOME, '.ds-bot', 'bot', 'state.lock')
const ERROR_CARD = /Could not reach the model service|refused this request|Retried \(|Something went wrong|went wrong/i
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const ms = (n) => (n < 0 ? '超时' : (n / 1000).toFixed(1) + ' 秒')
const lines = []
function log(m) {
  const l = new Date().toTimeString().slice(0, 8) + ' ' + m
  console.log(l)
  lines.push(l)
  writeFileSync(path.join(OUT, 'soak.log'), lines.join('\n') + '\n')
}

// ---------- 引擎：起、正常退出、崩溃 ----------
let launcher = null, launcherExit = null, BASE = '', cookie = '', starts = 0, port = 43100
async function startEngine(label) {
  rmSync(URLF, { force: true })
  starts += 1
  port += 1
  launcherExit = null
  const fd = openSync(path.join(OUT, 'engine.log'), 'a')
  launcher = spawn(NODE_BIN, [LAUNCHER, '--app', APP, '--home', HOME, '--url-file', URLF, '--port', String(port)], { detached: true, stdio: ['ignore', fd, fd] })
  closeSync(fd)
  writeFileSync(path.join(OUT, 'launcher.pid'), String(launcher.pid) + '\n')
  launcher.on('exit', (code, signal) => { launcherExit = { code, signal } })
  const t0 = Date.now()
  while (Date.now() - t0 < 90000) {
    if (existsSync(URLF)) {
      const url = readFileSync(URLF, 'utf8').trim()
      const m = url.match(/token=([^ ]+)/)
      if (m) {
        BASE = 'http://127.0.0.1:' + ((url.match(/:(\d+)/) || [])[1] || port)
        try {
          const r = await fetch(BASE + '/?token=' + m[1], { redirect: 'manual', signal: AbortSignal.timeout(10000) })
          cookie = (r.headers.get('set-cookie') || '').split(';')[0]
          if (cookie) { log('engine ' + label + '：' + (Date.now() - t0) + 'ms 就绪（第 ' + starts + ' 次启动）'); await sleep(1500); return true }
        } catch {}
      }
    }
    if (launcherExit) break
    await sleep(1000)
  }
  log('FAIL: 引擎没起来（' + label + '）：launcher ' + (launcherExit ? '已退出 ' + JSON.stringify(launcherExit) : '90 秒没就绪'))
  return false
}
// engine-host.mjs 只有一个子进程：引擎本身
function enginePid() {
  try { return Number(execFileSync('pgrep', ['-P', String(launcher.pid)]).toString().split('\n').filter(Boolean)[0]) || 0 } catch { return 0 }
}
async function waitLauncherExit(ms) {
  const t0 = Date.now()
  while (!launcherExit && Date.now() - t0 < ms) await sleep(200)
  return launcherExit
}
// 正常退出 = 用户退出应用：engine-host.mjs 收到 SIGTERM 后给引擎发 {type:'shutdown'}
async function stopGracefully(label) {
  const t0 = Date.now()
  // 只发给 launcher（engine-host.mjs），由它给引擎发 {type:'shutdown'}——和桌面壳退出应用同一条路；不给整个进程组发，引擎自己收到 SIGTERM 会走另一条收尾路径
  try { process.kill(launcher.pid, 'SIGTERM') } catch {}
  const ex = await waitLauncherExit(40000)
  if (!ex) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }
  log('正常退出 ' + label + '：' + (Date.now() - t0) + 'ms，launcher ' + JSON.stringify(launcherExit) + '，state.lock ' + (existsSync(LOCK) ? '还在（异常）' : '已清'))
  return !!ex
}
async function crash(label) {
  const pid = enginePid()
  if (!pid) { log('FAIL: 找不到引擎子进程，没法制造崩溃'); return false }
  const t0 = Date.now()
  process.kill(pid, 'SIGKILL')
  const ex = await waitLauncherExit(20000)
  log('崩溃 ' + label + '：SIGKILL 引擎 pid ' + pid + ' → launcher ' + JSON.stringify(launcherExit) + '（' + (Date.now() - t0) + 'ms），state.lock ' + (existsSync(LOCK) ? '留着（下次启动接管）' : '不在'))
  return !!ex
}

// ---------- 读数 ----------
const call = async (endpoint, payload) => {
  const r = await fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }), signal: AbortSignal.timeout(120000) })
  return r.json()
}
async function state() {
  try {
    const r = await call('state', { since: 0 })
    if (r && r.ok === false) { log('state 报错: ' + JSON.stringify(r).slice(0, 160)); return null }
    return (r && r.value) || null
  } catch (e) { log('state 请求失败: ' + String(e).slice(0, 120)); return null }
}
async function orch() {
  try {
    const r = await fetch(BASE + '/orchestrator/api/state', { headers: { 'x-orchestrator-request': '1' }, signal: AbortSignal.timeout(30000) })
    const j = await r.json()
    const ps = (j.permissions || {}).sessions || []
    const m = ps.find((s) => s.role === 'master' && s.sessionId === j.masterId) || null
    return { status: r.status, masterId: j.masterId, masters: ps.filter((s) => s.role === 'master').length, master: m ? m.sandbox + '/' + m.approval + '/decorated=' + m.decorated : null, def: JSON.stringify((j.permissions || {}).default || null), leaked: ((j.presets || {}).leaked || []).length }
  } catch (e) { return { status: 0, masterId: undefined, masters: 0, master: null, def: null, leaked: -1, error: String(e).slice(0, 100) } }
}
const botOf = (v, id) => (v.bots || []).find((b) => b.id === id) || {}
const chiefOf = (v) => (v.mainBotIds || [])[0]
// turn 号取 bot 条目的 latestTurn（界面数的那个）。exchangeTurns 只列「一问一答」式的轮次，暖场那一句 90 秒都没让它变（2026-12-08 小跑二）。
const lastTurn = (v, id) => { const n = Number(botOf(v, id).latestTurn); return Number.isFinite(n) ? n : 0 }
const idleNow = (v, id) => { const a = (v.activity || {})[id]; return a === undefined || a === null || a === 'idle' }
const botsSnap = (v) => (v.bots || []).map((b) => b.id + ':' + b.name).sort().join(' | ')
function sizes() {
  let sj = -1
  try { sj = statSync(path.join(HOME, '.ds-bot', 'bot', 'state.json')).size } catch {}
  let sess = 0
  try {
    const root = path.join(HOME, '.ds-bot', 'sessions')
    for (const d of readdirSync(root, { withFileTypes: true })) if (d.isDirectory()) sess += readdirSync(path.join(root, d.name)).length
  } catch {}
  return { stateJson: sj, sessions: sess }
}
// 插件自己的库：每张表几行（只读打开）
function counts() {
  const code = [
    'import sqlite3, sys, json',
    'con = sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri = True)',
    'out = {}',
    'for (name,) in con.execute("select name from sqlite_master where type = \'table\'"):',
    '    out[name] = con.execute(\'select count(*) from "\' + name + \'"\').fetchone()[0]',
    'print(json.dumps(out))',
  ].join('\n')
  try { return JSON.parse(execFileSync('python3', ['-c', code, path.join(STATEDIR, 'orchestrator.sqlite')]).toString()) } catch { return {} }
}
async function waitIdle(id, ms, label) {
  const t0 = Date.now()
  let calm = 0
  while (Date.now() - t0 < ms) {
    const v = await state()
    if (v) { calm = idleNow(v, id) ? calm + 1 : 0; if (calm >= 2) return Date.now() - t0 }
    await sleep(1000)
  }
  log('  等空闲超时：' + label + '（' + Math.round(ms / 1000) + ' 秒）')
  return -1
}
async function waitFile(file, want, ms) {
  const t0 = Date.now()
  while (Date.now() - t0 < ms) {
    try { if (readFileSync(file, 'utf8').trim() === want) return Date.now() - t0 } catch {}
    await sleep(1000)
  }
  return -1
}
// 等 Chief 接上话并空下来（turn 号前进且连续两次读到空闲）。返回 {ms, preview}；超时 ms=-1
async function waitReplied(chief, turn0, ms) {
  const t0 = Date.now()
  let calm = 0
  while (Date.now() - t0 < ms) {
    const v = await state()
    if (v && lastTurn(v, chief) > turn0) { calm = idleNow(v, chief) ? calm + 1 : 0; if (calm >= 3) return { ms: Date.now() - t0, preview: String(botOf(v, chief).preview || '') } }
    await sleep(1000)
  }
  return { ms: -1, preview: '' }
}
// 等这个 Bot 真的开新一轮（latestTurn 在 turn 开始时就前进）。只看 activity 不行：上一件活的 work 记录会晚一点才从 running 变成完成，
// 那一刻 activity 已经不是空闲——2026-12-08 第二次 20 单元，单元 11 和 16 因此在 Chief 还没派活的时候就「中断」了。
async function waitTurn(id, turn0, ms) {
  const t0 = Date.now()
  while (Date.now() - t0 < ms) {
    const v = await state()
    if (v && lastTurn(v, id) > turn0) return Date.now() - t0
    await sleep(500)
  }
  return -1
}
// 重启后两件事谁先来：暂停的委派（要点 Continue），还是结果文件自己落盘（自动续跑完了）。
async function waitPausedOrFile(file, want, ms) {
  const t0 = Date.now()
  while (Date.now() - t0 < ms) {
    const v = await state()
    const p = (v && v.work && v.work.paused) || []
    if (p.length) return { paused: p[0], ms: Date.now() - t0 }
    try { if (readFileSync(file, 'utf8').trim() === want) return { paused: null, fileMs: Date.now() - t0, ms: Date.now() - t0 } } catch {}
    await sleep(1000)
  }
  return { paused: null, fileMs: -1, ms: Date.now() - t0 }
}
async function waitPaused(ms) {
  const t0 = Date.now()
  while (Date.now() - t0 < ms) {
    const v = await state()
    const p = (v && v.work && v.work.paused) || []
    if (p.length) return p[0]
    await sleep(1000)
  }
  return null
}
// 点界面上的 Continue。返回点之前有几条暂停的委派
async function resumeAll(who) {
  const v = await state()
  const p = (v && v.work && v.work.paused) || []
  for (const w of p) {
    const r = await call('resume-work', { id: w.id })
    log('  ' + who + '：点 Continue（resume-work ' + String(w.id).slice(0, 28) + '）→ ' + (r && r.ok ? 'ok' : JSON.stringify(r).slice(0, 140)))
  }
  return p.length
}
function filesOkUpTo(n) {
  let ok = 0
  for (let i = 1; i <= n; i++) { try { if (readFileSync(path.join(WS, 'soak-' + i + '.txt'), 'utf8').trim() === 'ok-' + i) ok += 1 } catch {} }
  return ok
}

// ---------- 主流程 ----------
const units = [], events = []
let fails = 0, rotations = 0, sentCount = 0, base = null
const fail = (m) => { fails += 1; log('FAIL: ' + m) }
const resumeStuck = [], lostAfterRestart = []

async function checkpoint(label) {
  const v = await state()
  const o = await orch()
  const chief = v ? botOf(v, chiefOf(v)) : {}
  const rec = { label, at: new Date().toTimeString().slice(0, 8), bots: v ? botsSnap(v) : null, chiefSession: chief && String(chief.sessionId), masterId: o.masterId, masters: o.masters, master: o.master, def: o.def, leaked: o.leaked, ...sizes(), counts: counts() }
  events.push(rec)
  log('检查点「' + label + '」：Chief 会话 ' + String(rec.chiefSession).slice(0, 16) + '，插件 masterId ' + String(o.masterId).slice(0, 16) + (o.masterId === rec.chiefSession ? '（一致）' : '（不一致！）') + '，master ' + o.master + '，默认 ' + o.def + '，master 会话数 ' + o.masters + '，泄露的预设 ' + o.leaked + '，state.json ' + rec.stateJson + ' 字节，会话目录 ' + rec.sessions + ' 个，插件库 ' + JSON.stringify(rec.counts))
  if (o.masterId !== rec.chiefSession || o.masters !== 1) fail('检查点「' + label + '」：插件绑定不对（masterId ' + o.masterId + '，master 会话数 ' + o.masters + '）')
  if (o.leaked !== 0) fail('检查点「' + label + '」：内部预设泄露了 ' + o.leaked + ' 个')
  return rec
}

async function rotate(chief) {
  await waitIdle(chief, 120000, '轮转前等 Chief')
  const v0 = await state()
  const before = String(botOf(v0, chief).sessionId)
  let r = null, after = before
  for (let attempt = 1; attempt <= 3; attempt++) {
    r = await call('new-part', { botId: chief, manual: true })
    const t0 = Date.now()
    after = before
    while (Date.now() - t0 < 30000) { const v = await state(); after = String(botOf(v, chief).sessionId); if (after !== before) break; await sleep(500) }
    if (after !== before) break
    log('  轮转第 ' + attempt + ' 次没成：' + JSON.stringify(r).slice(0, 160))
    await sleep(10000)
  }
  let follow = -1
  const t1 = Date.now()
  while (Date.now() - t1 < 10000) { const o = await orch(); if (o.masterId === after) { follow = Date.now() - t1; break } await sleep(250) }
  const o = await orch()
  const ok = after !== before && follow >= 0 && o.masters === 1 && o.master === base.master
  log('轮转 ' + (rotations + 1) + '：Chief 会话 ' + before.slice(0, 16) + ' → ' + after.slice(0, 16) + '（new-part ' + (r && r.ok ? 'ok' : JSON.stringify(r).slice(0, 120)) + '），插件 ' + (follow >= 0 ? follow + 'ms 跟上' : '10 秒没跟上') + '，master 会话数 ' + o.masters + '，权限 ' + o.master)
  if (ok) rotations += 1
  else fail('轮转：会话没换、插件没跟上，或权限变了')
}

async function unit(i, chief, worker) {
  const interrupted = PLAN.gracefulAt.includes(i) || PLAN.crashAt.includes(i)
  const rec = { i, kind: interrupted ? (PLAN.gracefulAt.includes(i) ? 'graceful-stop' : 'crash') : 'normal', ok: false, sent: false }
  units.push(rec)
  const v0 = await state()
  if (!v0) { fail('单元 ' + i + '：读不到状态'); return }
  const file = path.join(WS, 'soak-' + i + '.txt')
  rmSync(file, { force: true })
  const w0 = lastTurn(v0, worker.id), c0 = lastTurn(v0, chief)
  // 要中断的单元让 worker 先等 40 秒再写文件：普通单元 7 到 10 秒就做完了，等发现 worker 开工再中断，活早就干完了（2026-12-08 第一次 20 单元）。
  const text = 'Task ' + i + ' of ' + UNITS + ': ask your worker Bot ' + worker.name + ' to create the file soak-' + i + '.txt in the team workspace with exactly this one line of text: ok-' + i + '.'
    + (interrupted ? ' The worker must first run the shell command sleep 40 (wait 40 seconds) and only after that create the file.' : '')
    + ' Delegate it to the worker — do not create the file yourself, and do not create, rename or delete any Bot. When the file exists, answer with one short line.'
  const t0 = Date.now()
  const send = async () => {
    const s = await call('send', { sessionId: botOf(v0, chief).sessionId, text })
    const good = !!s && s.ok !== false
    if (good) sentCount += 1
    return good
  }
  if (!(await send())) { fail('单元 ' + i + '：发送失败'); return }
  rec.sent = true
  if (interrupted) {
    rec.busyMs = await waitTurn(worker.id, w0, 150000)
    if (rec.busyMs < 0) log('  单元 ' + i + '：150 秒没等到 worker 开新一轮，照样中断')
    else await sleep(FAST ? 3000 : 20000) // worker 开工 20 秒后再中断：它的 sleep 40 肯定已经在跑
    if (rec.kind === 'graceful-stop') { await stopGracefully('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）'); if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN') }
    else { await crash('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）'); if (!(await startEngine('崩溃之后'))) throw new Error('ENGINE_DOWN') }
    // 2026-12-08 实测的两种形态：正常退出后 worker 自己接着干（不要人点，整件事从头重做一遍）；崩溃后出一条暂停的委派
    // （interrupted_tools），点了 Continue 才重做。这里两种都接受，只记下看到的是哪一种；活有没有丢看结果文件。
    const first = await waitPausedOrFile(file, 'ok-' + i, rec.kind === 'graceful-stop' ? 240000 : 60000)
    const p = first.paused
    rec.paused = p ? { id: String(p.id).slice(0, 28), reason: p.reason, afterMs: first.ms } : null
    if (!p && first.fileMs >= 0) { rec.autoResumed = true; rec.fileMs = first.fileMs; log('  单元 ' + i + '：重启后没有暂停的委派，结果文件 ' + ms(first.fileMs) + ' 自己落盘了（活被自动续跑完）') }
    if (p) {
      const r = await call('resume-work', { id: p.id })
      rec.resume = r && r.ok ? 'ok' : JSON.stringify(r).slice(0, 140)
      if (!r || !r.ok) resumeStuck.push(i)
    } else if (!rec.autoResumed) {
      log('  单元 ' + i + '：重启后 ' + ms(first.ms) + ' 内既没有暂停的委派、结果文件也没落盘，继续等到上限')
    }
  }
  // 只按时间等，不按「看起来停住了」提前下结论：2026-12-08 第四次 20 单元，worker 在等后台任务（job_output wait）时 activity 显示空闲，
  // 我据此判「停住了」，两个崩溃单元被误判——实际点 Continue 后 55 秒和 48 秒文件都落盘了。
  if (!rec.autoResumed) rec.fileMs = await waitFile(file, 'ok-' + i, 360000)
  rec.idleMs = rec.fileMs < 0 ? -1 : await waitIdle(chief, 180000, '单元 ' + i + ' 等 Chief')
  const left = await resumeAll('单元 ' + i)
  if (left) {
    rec.leftoverPaused = left
    if (rec.fileMs < 0) rec.fileMs = await waitFile(file, 'ok-' + i, 240000)
  }
  const v1 = await state()
  rec.chiefTurns = v1 ? lastTurn(v1, chief) - c0 : -1
  rec.workerTurns = v1 ? lastTurn(v1, worker.id) - w0 : -1
  rec.preview = v1 ? String(botOf(v1, chief).preview || '').replace(/\s+/g, ' ').slice(0, 100) : ''
  rec.errorCard = ERROR_CARD.test(rec.preview)
  rec.totalMs = Date.now() - t0
  rec.ok = rec.fileMs >= 0 && rec.idleMs >= 0 && rec.chiefTurns >= 1 && !rec.errorCard && !rec.leftoverPaused
  log('单元 ' + i + '/' + UNITS + '（' + rec.kind + '）：' + (rec.ok ? 'OK' : 'FAIL') + ' — 结果文件 ' + ms(rec.fileMs) + '，Chief 空下来 ' + ms(rec.idleMs) + '，Chief ' + rec.chiefTurns + ' 轮，worker ' + rec.workerTurns + ' 轮'
    + (rec.paused ? '；重启后 ' + ms(rec.paused.afterMs) + ' 出现暂停的委派（' + rec.paused.reason + '）→ Continue ' + rec.resume : '') + (rec.autoResumed ? '；重启后活被自动续跑（没有要人点的 Continue）' : '')
    + (rec.leftoverPaused ? '；收尾时还剩 ' + rec.leftoverPaused + ' 条暂停的委派，已点 Continue' : '')
    + (rec.errorCard ? '；末条像报错卡：' + rec.preview : ''))
  if (!rec.ok) fails += 1
}

async function main() {
  const T0 = Date.now()
  log('soak 开始：' + UNITS + ' 个单元' + (FAST ? '（--fast 小跑）' : '') + '；中途事件 ' + JSON.stringify(PLAN))
  if (!(await startEngine('初始'))) process.exit(2)
  const v0 = await state()
  if (!v0) { fail('读不到状态'); process.exit(1) }
  const chief = chiefOf(v0), worker = (v0.bots || []).find((b) => b.id !== chief)
  if (!chief || !worker) { fail('这个 home 里没有 Chief 或没有 worker（要先跑 fresh-boot.sh）'); process.exit(2) }
  base = await checkpoint('开始')
  log('Bot 名单：' + base.bots + '；worker：' + worker.name)
  // 清场：fresh-boot 的 A7 是在 worker 干活途中重启引擎的，home 上会留下一条暂停的委派（界面上是「Paused delegation … Continue / Cancel」）。
  // 人在用的时候自己会点；这里按「取消测试遗留」处理，免得后面的单元被它挡住。
  const stale = []
  for (let guard = 0; guard < 10; guard++) {
    const v = await state()
    const p = (v && v.work && v.work.paused) || []
    if (!p.length) break
    for (const w of p) { const r = await call('cancel-work', { id: w.id, reason: 'soak clean start' }); stale.push(String(w.reason || w.id).slice(0, 40) + (r && r.ok ? '' : '（没取消成功）')) }
    await sleep(1500)
  }
  if (stale.length) log('清场：取消了这个 home 上遗留的暂停委派 ' + stale.length + ' 条（' + stale.join(', ') + '）')
  // 暖场：先确认 Chief 真能回话。没有 key 时它每一轮都立刻出错，不先验会白等几分钟。
  await waitIdle(chief, 60000, '暖场前')
  const h0 = lastTurn(await state(), chief)
  const hello = await call('send', { sessionId: botOf(await state(), chief).sessionId, text: 'Reply with exactly the word PONG and nothing else. Do not use any tools.' })
  if (!hello || hello.ok === false) { fail('暖场：发送失败 ' + JSON.stringify(hello).slice(0, 140)); log('RESULT: FAIL (1)'); process.exit(2) }
  sentCount += 1
  const warmed = await waitReplied(chief, h0, 90000)
  if (warmed.ms < 0 || !/PONG/i.test(warmed.preview)) {
    fail('暖场：Chief 90 秒内没有回 PONG（末条：' + warmed.preview.replace(/\s+/g, ' ').slice(0, 100) + '）——先查模型网关和 key：引擎进程的环境里要有 DSH_LITELLM_API_KEY')
    log('RESULT: FAIL (1)')
    process.exit(2)
  }
  log('暖场：Chief ' + ms(warmed.ms) + ' 回了 PONG')
  for (let i = 1; i <= UNITS; i++) {
    await unit(i, chief, worker)
    if (PLAN.rotateAfter.includes(i)) await rotate(chief)
    if (PLAN.gracefulAt.includes(i) || PLAN.crashAt.includes(i)) {
      await checkpoint('单元 ' + i + ' 之后')
      const okFiles = filesOkUpTo(i - 1)
      if (okFiles !== i - 1) fail('重启后之前的文件丢了：' + okFiles + '/' + (i - 1))
    }
  }
  const end = await checkpoint('结束')
  const filesOk = filesOkUpTo(UNITS)
  if (filesOk !== UNITS) fail('结果文件：内容正确的只有 ' + filesOk + '/' + UNITS + ' 份')
  if (end.bots !== base.bots) fail('Bot 名单变了：' + base.bots + ' → ' + end.bots)
  if (rotations < (FAST ? 2 : 3)) fail('会话段轮转只成了 ' + rotations + ' 次')
  // 按时间先后取前一半和后一半比较（2026-12-08 第一次提交前发现写成了排序后取头尾：那是「最快的几个对最慢的几个」，和退化无关）
  const normal = units.filter((u) => u.ok && u.kind === 'normal').map((u) => u.totalMs)
  const med = (arr) => (arr.length ? arr[Math.floor(arr.length / 2)] : 0)
  const half = Math.max(1, Math.min(6, Math.floor(normal.length / 2)))
  const first = med(normal.slice(0, half)), last = med(normal.slice(-half))
  if (normal.length && last > first * 3 + 30000) fail('耗时退化：正常单元的中位数，前 ' + half + ' 个 ' + ms(first) + '，后 ' + half + ' 个 ' + ms(last))
  for (const u of units) if (u.sent && (u.kind === 'crash' || u.kind === 'graceful-stop') && u.fileMs < 0) lostAfterRestart.push(u.i)
  if (lostAfterRestart.length) fail('重启后这件活没做完（结果文件到上限也没落盘）：' + lostAfterRestart.join(', '))
  if (resumeStuck.length) fail('点了 Continue 没恢复的单元：' + resumeStuck.join(', '))
  const c0 = base.counts, c1 = end.counts
  if (typeof c1.trigger === 'number') {
    if (c1.trigger - c0.trigger !== sentCount) fail('插件记账：trigger 多了 ' + (c1.trigger - c0.trigger) + ' 条，发出去的话 ' + sentCount + ' 句')
    if ((c1.ticket || 0) - (c0.ticket || 0) !== 0) fail('插件开了工单：' + (c0.ticket || 0) + ' → ' + (c1.ticket || 0))
    if ((c1.effect || 0) - (c0.effect || 0) !== 0) fail('插件产生了副作用：' + (c0.effect || 0) + ' → ' + (c1.effect || 0))
  } else fail('读不到插件库的计数')
  if (end.master !== base.master || end.masters !== 1 || end.masterId !== end.chiefSession) fail('结束时的绑定或权限不对：' + JSON.stringify({ master: end.master, masters: end.masters }))
  if (end.stateJson > base.stateJson * 5 + 500000) fail('state.json 涨得太多：' + base.stateJson + ' → ' + end.stateJson)
  log('汇总：' + UNITS + ' 个单元里 ' + units.filter((u) => u.ok).length + ' 个通过；引擎启动 ' + starts + ' 次；轮转 ' + rotations + ' 次；总耗时 ' + ms(Date.now() - T0)
    + '；正常单元耗时中位数 ' + ms(med(normal)) + '（前 ' + half + ' 个 ' + ms(first) + '，后 ' + half + ' 个 ' + ms(last) + '）'
    + '；正常退出后自动续跑 ' + units.filter((u) => u.kind === 'graceful-stop' && u.autoResumed).length + '/' + units.filter((u) => u.kind === 'graceful-stop').length + '，崩溃后出现暂停的委派 ' + units.filter((u) => u.kind === 'crash' && u.paused).length + '/' + units.filter((u) => u.kind === 'crash').length
    + '；state.json ' + base.stateJson + ' → ' + end.stateJson + ' 字节；会话目录 ' + base.sessions + ' → ' + end.sessions
    + '；插件库 ' + JSON.stringify(c0) + ' → ' + JSON.stringify(c1))
  writeFileSync(path.join(OUT, 'soak.json'), JSON.stringify({ units: UNITS, fast: FAST, plan: PLAN, starts, rotations, sentCount, secs: Math.round((Date.now() - T0) / 1000), units_detail: units, events, fails }, null, 2) + '\n')
  log('RESULT: ' + (fails ? 'FAIL (' + fails + ')' : 'PASS'))
  process.exit(fails ? 1 : 0)
}
main().catch((e) => {
  log('FAIL: 驱动自己中断了：' + String(e && e.stack || e).slice(0, 400))
  log('RESULT: FAIL (' + (fails + 1) + ')')
  process.exit(1)
})
