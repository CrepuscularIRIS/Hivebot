#!/usr/bin/env node
// tail-probe.mjs —— 量 DS-Bot 的 bot 条目上「会话尾」什么时候到（第 36 轮，查 K-067 的原因）。
// 起法 soak.mjs 一样（engine-host.mjs + --url-file）；引擎就绪后每 200 毫秒读一次 /api/bot 的 state，
// 记每个 Bot 条目上 lastAt、preview、latestTurn、lastBotAt 第一次出现的时刻（相对引擎就绪）。只读，不发消息、不要 key。
// 用法：node tail-probe.mjs <home> <app> <node> <launcher> <url-file> <输出 json> [秒=45] [端口=43105]
import { spawn } from 'node:child_process'
import { closeSync, existsSync, mkdirSync, openSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import path from 'node:path'
const [HOME, APP, NODE_BIN, LAUNCHER, URLF, OUTF, SECS = '45', PORT = '43105'] = process.argv.slice(2)
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const port = Number(PORT)
rmSync(URLF, { force: true })
mkdirSync(path.dirname(OUTF), { recursive: true })
const fd = openSync(path.join(path.dirname(OUTF), 'tail-probe-engine.log'), 'a')
const launcher = spawn(NODE_BIN, [LAUNCHER, '--app', APP, '--home', HOME, '--url-file', URLF, '--port', String(port)], { detached: true, stdio: ['ignore', fd, fd] })
closeSync(fd)
let exited = null
launcher.on('exit', (code, signal) => { exited = { code, signal } })
let BASE = '', cookie = '', readyAt = 0
while (!readyAt) {
  if (exited) { console.log('engine exited before ready ' + JSON.stringify(exited)); process.exit(2) }
  if (existsSync(URLF)) {
    const url = readFileSync(URLF, 'utf8').trim()
    const m = url.match(/token=([^ ]+)/)
    if (m) {
      BASE = 'http://127.0.0.1:' + ((url.match(/:(\d+)/) || [])[1] || port)
      try {
        const r = await fetch(BASE + '/?token=' + m[1], { redirect: 'manual', signal: AbortSignal.timeout(10000) })
        cookie = (r.headers.get('set-cookie') || '').split(';')[0]
        if (cookie) readyAt = Date.now()
      } catch {}
    }
  }
  if (!readyAt) await sleep(200)
}
const call = async (endpoint, payload) => {
  const r = await fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }), signal: AbortSignal.timeout(20000) })
  return r.json()
}
const first = {}, snaps = {}, reads = { ok: 0, failed: 0 }
const KEYS = ['lastAt', 'preview', 'latestTurn', 'lastBotAt']
const t0 = Date.now()
let lastMs = 0
while ((lastMs = Date.now() - readyAt) < Number(SECS) * 1000) {
  let v = null
  try { const r = await call('state', { since: 0 }); if (r && r.ok !== false) v = r.value || null } catch {}
  if (v) {
    reads.ok += 1
    for (const b of v.bots || []) {
      const f = (first[b.id] ||= { name: b.name, sessionId: b.sessionId, seenAtMs: null, keys: {} })
      if (f.seenAtMs === null) f.seenAtMs = Date.now() - readyAt
      for (const k of KEYS) if (b[k] !== undefined && f.keys[k] === undefined) { f.keys[k] = Date.now() - readyAt; (snaps[b.id] ||= {})[k] = b[k] }
    }
  } else reads.failed += 1
  await sleep(200)
}
const end = {}
try { const r = await call('state', { since: 0 }); for (const b of (r.value || {}).bots || []) end[b.id] = { name: b.name, sessionId: b.sessionId, lastAt: b.lastAt, preview: String(b.preview ?? '').slice(0, 80), latestTurn: b.latestTurn, lastBotAt: b.lastBotAt } } catch {}
try { process.kill(launcher.pid, 'SIGTERM') } catch {}
const tEnd = Date.now()
while (!exited && Date.now() - tEnd < 30000) await sleep(200)
if (!exited) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {} }
writeFileSync(OUTF, JSON.stringify({ home: HOME, secs: Number(SECS), reads, first, snaps, end, launcherExit: exited, lockLeft: existsSync(path.join(HOME, '.ds-bot', 'bot', 'state.lock')) }, null, 2) + '\n')
console.log(JSON.stringify({ reads, first, end, launcherExit: exited }))
