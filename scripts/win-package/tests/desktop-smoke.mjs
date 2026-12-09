// Run in a disposable Windows account with DS Bot open on localhost CDP port 9325.
// The desktop handles first-run prompts and model selection. Team operations use its own UI API.
import assert from 'node:assert/strict'
import fs from 'node:fs/promises'
import path from 'node:path'
import os from 'node:os'
import { randomBytes } from 'node:crypto'
const port = 9325
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
async function until(fn, timeout, description) {
  const end = Date.now() + timeout
  while (Date.now() < end) {
    const value = await fn()
    if (value) return value
    await delay(1000)
  }
  throw Error('Timed out waiting for ' + description)
}
async function evaluate(page, expression) {
  const ws = new WebSocket(page.webSocketDebuggerUrl)
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { ws.close(); reject(Error('Desktop response timeout')) }, 30000)
    ws.onopen = () => ws.send(JSON.stringify({id: 1, method: 'Runtime.evaluate', params: {expression, awaitPromise: true, returnByValue: true}}))
    ws.onerror = () => { clearTimeout(timer); reject(Error('Desktop connection failed')) }
    ws.onmessage = ev => {
      const m = JSON.parse(ev.data)
      if (m.id !== 1) return
      clearTimeout(timer); ws.close()
      if (m.error || m.result.exceptionDetails) reject(Error(m.result?.exceptionDetails?.exception?.description || 'Desktop evaluation failed'))
      else resolve(m.result.result.value)
    }
  })
}
const pages = async () => {
  try { return (await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).filter(p => p.type === 'page') }
  catch { return [] }
}
const click = text => '(() => { const b = [...document.querySelectorAll("button")].find(b => b.getClientRects().length && b.innerText.trim().includes('+JSON.stringify(text)+')); if (b) { b.click(); return true } return false })()'
const model = process.env.HIVEBOT_TEST_MODEL || 'glm-5.3-flash'
const page = await until(async () => {
  for (const p of await pages()) {
    try {
      for (const caption of ['Turn all off','Not now']) await evaluate(p, click(caption))
      if (/^http:\/\/127\.0\.0\.1/.test(p.url) && await evaluate(p, click(model))) return p
    } catch { /* windows are replaced during startup */ }
  }
}, 180000, 'first-run model button')
console.log('PASS model selected in desktop')
const call = (endpoint,payload) => evaluate(page, `(async () => {
  const r = await fetch('/api/bot',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(${JSON.stringify({endpoint,payload})})})
  const j = await r.json(); if(!j.ok) throw Error('DS-Bot '+${JSON.stringify(endpoint)}+' '+JSON.stringify(j.error)); return j.value
})()`)
const state = () => call('state',{since:0})
const chief = await until(async () => {
  const s = await state()
  const b = s.bots.find(b => b.id === s.mainBotIds[0])
  if (b?.preview && !b.setupPending && !s.activity[b.id] && b.latestTurn > 0) return b
},120000,'Chief opening')
console.log('PASS Chief opened before any user request:', String(chief.preview).slice(0,150))
const id = randomBytes(3).toString('hex')
const name = 'Recorder'+id
const token = 'HIVEBOT-'+id
const filename = 'classroom-'+id+'.txt'
const worker = await call('create-bot',{name,role:'Record classroom results',model})
const room = await call('create-room',{name:'Classroom '+id,members:[chief.id,worker.id],admin:chief.id})
console.log('PASS created member and group', name, room.name)
const text = '@'+name+' please use your file writing tool to create '+filename+' in the shared team workspace. Write exactly '+token+' on a single line. Reply in this group with the file name when done.'
await call('send',{sessionId:room.sessionId || room.id,text})
console.log('PASS group request accepted')
const target = path.join(process.env.HIVEBOT_TEST_WORKSPACE || path.join(os.homedir(),'DS Bot'), filename)
await until(async () => (await fs.readFile(target,'utf8').catch(()=>'' )).trim() === token,210000,'exact worker result file')
const msg = await until(async () => {
  const history = await call('room-chat',{roomId:room.id})
  return history.items.find(m => m.kind === 'bot' && (m.botId === worker.id || m.name === name) && m.text?.includes(filename))
}, 90000,'member reply in group')
assert.ok(msg)
const history = await call('room-chat',{roomId:room.id})
assert.equal(history.items.filter(m => m.kind === 'user' && m.text === text).length,1)
await evaluate(page, click(room.name))
console.log('PASS group member replied and result verified',filename,token)
