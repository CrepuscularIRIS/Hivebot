import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EventEmitter, once } from 'node:events'
import { createServer } from 'node:http'
import { handle, originOf } from './rakazo-host.mjs'

test('origins only, HTTP permitted on loopback only', () => {
  assert.equal(originOf('http://[::1]:3000/'),'http://[::1]:3000')
  assert.equal(originOf('https://app.rakazo.com'),'https://app.rakazo.com')
  for (const invalid of ['file:///tmp/path','http://example.org','https://example.org/api',
    'https://login:password@example.org','https://example.org/?key=oops','https://example.org/#secret']) {
    assert.throws(()=>originOf(invalid))
  }
})

async function fixture(t) {
  const calls = []
  const server = createServer(async (req,res)=>{
    let body=''
    for await(const chunk of req) body+=chunk
    calls.push([req.method,req.url,body,req.headers.authorization])
    if (req.headers.authorization !== 'Bearer local-fixture') return res.writeHead(401).end()
    if (req.url.endsWith('/models')) return res.end(JSON.stringify({data:[{id:'scout',name:'Scout',owned_by:'Office'}]}))
    if (req.url.endsWith('/redirect')) return res.writeHead(307,{location:'/credential-sink'}).end()
    if (req.url.endsWith('/events')) {
      res.write('event: task\r\ndata: {"id":"a","status":"working","output":"i"}\r\n\r\n')
      res.write(': ping\n\nevent: task\ndata: {"id":"a","status":"completed",')
      return res.end('"output":"done"}\n\n')
    }
    if (req.url.endsWith('/tasks')) return res.end('{"id":"a","status":"working","callback_secret":"not-for-renderer"}')
    if (req.url.endsWith('/messages')) return res.end('{"id":"b","status":"completed","output":"done"}')
    res.end('{"id":"a","status":"needs_input","question":"More?"}')
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  t.after(()=>{ server.close(); server.closeAllConnections() })
  const win = new EventEmitter()
  const origin='http://127.0.0.1:'+server.address().port
  const connect={op:'connect',origin,key:'local-fixture'}
  const result=await handle(win,connect)
  assert.deepEqual(result,{origin,bots:[{id:'scout',name:'Scout',space:'Office'}]})
  return {win,connect,calls,send:req=>handle(win,req)}
}

test('task events, ID changes, no callback secrets or extra inputs',async t=>{
  const {send,calls}=await fixture(t)
  const created=await send({op:'create',bot:'scout',input:'hello',callback_url:'ignore'})
  assert.equal(created.task.id,'a')
  assert.equal(created.task.callback_secret,undefined)
  assert.deepEqual(JSON.parse(calls[1][2]),{bot:'scout',input:'hello'})
  const done=await send({op:'watch',id:'a',output:'i'})
  assert.equal(done.task.output,'done')
  assert.equal((await send({op:'read',id:'a'})).task.question,'More?')
  assert.equal((await send({op:'reply',id:'a',input:'yes'})).task.id,'b')
  assert.equal(calls.length,5)
})

test('no arbitrary routes, redirects, unlisted bots or cross-window calls',async t=>{
  const {send,calls}=await fixture(t)
  for (const req of [{op:'read',id:'../models'},{op:'read',id:'?q'},{op:'create',bot:'other',input:'hi'},
    {op:'reply',id:'valid',input:'  '},{op:'delete',id:'valid'}]) assert.ok((await send(req)).error)
  assert.equal((await handle(new EventEmitter(),{op:'read',id:'a'})).error,'disconnected')
  assert.equal(calls.length,1)
  assert.equal((await send({op:'read',id:'redirect'})).error,'read')
  assert.equal(calls.length,2)
})

test('key removed on reconnect failure, reload, disconnect and close',async t=>{
  const {send,win,connect}=await fixture(t)
  for (const clear of [()=>send({...connect,key:'bad'}),()=>win.emit('did-start-loading'),
    ()=>send({op:'disconnect'}),()=>win.emit('destroyed')]) {
    await clear()
    assert.equal((await send({op:'read',id:'a'})).error,'disconnected')
    assert.equal(win.listenerCount('destroyed'),0)
    await send(connect)
  }
})

import { progress } from './progress.mjs'

test('board flags paused and blocked work, excludes history and preserves source order',()=>{
  const tasks=[{status:'active'},{status:'done'},{status:'review'},{status:'blocked'}]
  const view=progress({tasks,goal:{status:'paused'}})
  assert.equal(view.attention,true)
  assert.deepEqual(view.tasks.map(t=>t.status),['blocked','review','active'])
  assert.equal(tasks[0].status,'active')
  assert.equal(progress({goal:{status:'complete'}}).visible,false)
  assert.equal(progress({goal:{status:'active'}}).attention,false)
  assert.equal(progress({goal:{status:'paused'}}).visible,true)
})
