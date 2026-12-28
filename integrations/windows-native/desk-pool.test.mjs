import test from 'node:test'
import assert from 'node:assert/strict'
import {desktopPool,action} from './desk-pool.mjs'

function rig(t){
  let epoch=1,clock=1
  const members=['a','b']
  const trace=[]
  const runtime={botOf:id=>members.includes(id)?{id}:undefined,roomOf:id=>id==='room'?{members}:undefined,
    readOnly(){},hiveDeskEpoch(){return epoch},isComputerBusy:()=>false}
  const pool=desktopPool(runtime,(_home,botId,groupId,close)=>({
    ready:Promise.resolve({ready:true}),
    send:async req=>{trace.push([botId,groupId,req]);return req.op==='frame'?{png:'iVBORw0KGgo='}:{ok:true}},
    close
  }),()=>clock)
  t.after(()=>pool.dispose())
  const ui=(botId,op,body)=>pool.desktop({botId,op,...body})
  const model=(botId,op,groupId=null,extra={})=>pool.tool({op,...extra},{agent:{id:botId}},
    ()=>({botId,groupId}),async()=>({attachmentId:'ok'}))
  const approve=async(botId,seat)=>{
    const {waiting}=await ui(botId,'status')
    assert.ok(waiting?.id)
    return ui(botId,'answer',{seat,requestId:waiting.id,approve:true})
  }
  return {pool,trace,ui,model,approve,expire:()=>clock+=60001,revoke:()=>epoch++,members}
}

test('per-member control, stale scope, generation fencing, handback and explicit approval',async t=>{
  const {trace,ui,model,approve,expire,revoke}=rig(t)
  const a=await ui('a','start')
  const b=await ui('b','start',{groupId:'room'})
  assert.notEqual(a.seat,b.seat)
  assert.equal((await ui('a','take',{seat:b.seat})).error,'stopped')
  assert.match(await model('a','frame','room'),/No isolated/)
  assert.match(await model('b','frame'),/No isolated/)
  const view=model('a','frame')
  const id=(await ui('a','status')).waiting.id
  await ui('a','take',a)
  assert.match(await view,/Not approved/)
  assert.equal((await ui('a','answer',{seat:a.seat,requestId:id,approve:true})).error,'expired')
  const other=model('b','frame','room')
  await approve('b',b.seat)
  assert.equal((await other).attachment.attachmentId,'ok')
  assert.match(await model('a','frame'),/user control/)
  assert.equal((await ui('b','click',{seat:b.seat,x:1,y:2})).error,'expired')
  expire()
  assert.equal((await ui('a','status')).held,false)
  assert.match(await model('a','text',null,{text:'hello'}),/new frame/)
  const input=model('b','click','room',{x:1,y:2})
  revoke()
  await approve('b',b.seat)
  assert.match(await input,/Not approved/)
  assert.deepEqual(trace,[['b','room',{op:'frame'}]])
})

test('restart retires prior seat; removal withdraws pending group access and closes the worker',async t=>{
  const {ui,model,members,pool,trace}=rig(t)
  const a=await ui('a','start',{groupId:'room'})
  await ui('a','stop',a)
  const again=await ui('a','start',{groupId:'room'})
  assert.notEqual(a.seat,again.seat)
  assert.equal((await ui('a','stop',a)).error,'stopped')
  const read=model('a','frame','room')
  members.shift()
  assert.deepEqual(await ui('a','status'),{})
  assert.match(await read,/Not approved/)
  assert.equal(pool.has('a'),false)
  assert.equal(trace.length,0)
})

test('only bounded gestures enter the guest; never accept host arguments',()=>{
  for(const req of [{op:'shell'},{op:'click',x:960,y:4},{op:'text',text:'a\nb'},{op:'key',key:'alt+Tab'},
    {op:'text',text:'\u202eHIDE'},{op:'drag',x:1,y:2,end:{x:1,y:-1}}])assert.equal(action(req),undefined)
  assert.deepEqual(action({op:'frame',appearance:1,pid:12,hover:{x:1,y:2}}),{op:'frame'})
})

test('idle reclamation, cancellation and startup failures never fall back to the host',async t=>{
  const {ui,model,expire,pool}=rig(t)
  await ui('a','start')
  const pending=model('a','frame')
  for(let i=0;i<10;i++)expire()
  assert.deepEqual(await ui('a','status'),{})
  assert.match(await pending,/Not approved/)
  assert.equal(pool.has('a'),false)
  const offline=desktopPool({botOf:()=>({}),readOnly:()=>undefined},()=>{throw Error('missing runtime')})
  try{
    assert.deepEqual(await offline.desktop({op:'start',botId:'a'}),{error:'offline'})
    assert.equal(offline.has('a'),false)
  }finally{offline.dispose()}
})

test('one action consumes observation, wrong approvals and duplicate requests have no effect',async t=>{
  const {ui,model,approve,trace}=rig(t)
  const a=await ui('a','start')
  const first=model('a','frame')
  assert.match(await model('a','frame'),/pending/)
  assert.deepEqual(await ui('a','answer',{seat:a.seat,requestId:'stale',approve:true}),{error:'expired'})
  await approve('a',a.seat)
  await first
  const write=model('a','text',null,{text:'demo'})
  await approve('a',a.seat)
  assert.match(await write,/delivered/)
  assert.match(await model('a','text',null,{text:'demo'}),/new frame/)
  assert.deepEqual(trace.map(row=>row[2]),[{op:'frame'},{op:'text',text:'demo'}])
})
