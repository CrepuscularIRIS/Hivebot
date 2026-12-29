import test from 'node:test'
import assert from 'node:assert/strict'
import {desktopPool,action} from './desk-pool.mjs'
import {wslArguments} from './desk-worker.mjs'

test('Windows uses one explicitly selected guest distribution without changing command or home',()=>{
  assert.deepEqual(wslArguments(),['--distribution','Ubuntu-24.04','--cd','/','--exec','/usr/bin/python3'])
  for(const name of ['Ubuntu','Ubuntu-24.04','Work Ubuntu_2','开发机']){
    assert.deepEqual(wslArguments(name),['--distribution',name,'--cd','/','--exec','/usr/bin/python3'])
  }
  for(const name of ['','--help',' name','Ubuntu ','a\nb','name"','../distro','a'.repeat(65),null]){
    assert.throws(()=>wslArguments(name),/Invalid WSL distribution/)
  }
})

function rig(t){
  let epoch=1,clock=1
  const members=['a','b']
  const trace=[]
  const runtime={botOf:id=>members.includes(id)?{id}:undefined,roomOf:id=>id==='room'?{members}:undefined,
    readOnly(){},hiveDeskEpoch(){return epoch},isComputerBusy:()=>false,hiveClearAccess:()=>false}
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

test('switching to an isolated desktop clears only that member after a successful launch',async t=>{
  const cleared=[]
  const pool=desktopPool({
    botOf:id=>({id}),readOnly(){},hiveClearAccess(id){cleared.push(id)}
  },(_,id)=>({ready:Promise.resolve({ready:id!=='failed'}),close(){}}))
  t.after(()=>pool.dispose())
  const start=botId=>pool.desktop({op:'start',botId})
  assert.equal((await start('failed')).error,'offline')
  assert.deepEqual(cleared,[])
  const seat=await start('a')
  assert.equal(seat.ready,true)
  assert.equal((await start('a')).error,'busy')
  await pool.desktop({op:'stop',botId:'a',seat:seat.seat})
  assert.deepEqual(cleared,['a'])
})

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
  assert.equal((await ui('b','status')).waiting,undefined)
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

test('parallel reviews disclose no payload in the list and bind answers to the right request',async t=>{
  const {ui,model,trace,approve,expire}=rig(t)
  const a=await ui('a','start')
  const b=await ui('b','start',{groupId:'room'})
  const list=async()=>(await ui(null,'inbox')).requests
  const first=model('a','frame')
  const other=model('b','frame','room')
  const [left,right]=await list()
  assert.equal(trace.length,0)
  assert.equal(right.seconds,60)
  assert.equal(right.groupId,'room')
  assert.deepEqual(await ui('b','review',{seat:b.seat,requestId:left.id}),{error:'expired'})
  assert.equal(trace.length,0)
  assert.ok((await ui('b','review',{seat:b.seat,requestId:right.id})).png)
  assert.deepEqual(await list(),[left,right])
  await approve('b',b.seat)
  assert.ok((await other).attachment)
  const input=model('b','text','room',{text:'sensitive'})
  const rows=await list()
  assert.equal(rows.length,2)
  assert.equal(rows[1].op,'text')
  assert.deepEqual(Object.keys(rows[1]).sort(),['botId','groupId','id','op','seat','seconds'])
  assert.equal((await ui('b','answer',{seat:b.seat,requestId:right.id,approve:true})).error,'expired')
  await ui('a','take',a)
  assert.match(await first,/Not approved/)
  assert.equal((await list()).length,1)
  expire()
  assert.deepEqual(await list(),[])
  assert.match(await input,/Not approved/)
  assert.deepEqual(trace.map(([bot,,req])=>[bot,req.op]),[['b','frame'],['b','frame']])
})

test('replaced chat withdraws a pending review even when scope lookup throws',async t=>{
  const {pool,ui,trace}=rig(t)
  const {seat}=await ui('a','start')
  let stale=false
  const turn=pool.tool({op:'frame'},{agent:{id:'one'}},()=>{
    if(stale)throw Error('not the current chat')
    return {botId:'a',groupId:null}
  },()=>{throw Error('must not save')})
  const {waiting}=await ui('a','status')
  stale=true
  assert.deepEqual(await ui(null,'inbox'),{running:1,requests:[]})
  assert.equal((await ui('a','review',{seat,requestId:waiting.id})).error,'expired')
  assert.match(await turn,/Not approved/)
  assert.equal(trace.length,0)
})

test('revoking group access mid-capture with two previews discards both frames',async t=>{
  let member=true,finish
  const calls=[]
  const pool=desktopPool({
    botOf:id=>({id}),readOnly(){},roomOf:()=>({members:member?['a']:[]}),hiveClearAccess(){}
  },()=>({ready:Promise.resolve({ready:true}),close(){},
    send:req=>{calls.push(req.op);return new Promise(resolve=>{finish=resolve})}}))
  t.after(()=>pool.dispose())
  const req={botId:'a',groupId:'team'}
  const {seat}=await pool.desktop({...req,op:'start'})
  const preview=()=>pool.desktop({...req,op:'frame',seat})
  const first=preview(),second=preview()
  assert.deepEqual(calls,['frame'])
  member=false
  finish({png:'iVBORw0KGgo='})
  for(const result of await Promise.all([first,second])){
    assert.equal(result.png,undefined)
    assert.equal(result.error,'stopped')
  }
  assert.equal(pool.has('a'),false)
})

test('denial consumes the observation only for that member',async t=>{
  const {ui,model,approve,trace}=rig(t)
  const seats=await Promise.all(['a','b'].map(async id=>{
    const {seat}=await ui(id,'start')
    const view=model(id,'frame')
    await approve(id,seat)
    assert.ok((await view).attachment)
    return seat
  }))
  const input=id=>model(id,'text',null,{text:'hello'})
  const a=input('a'),b=input('b')
  const {waiting}=await ui('a','status')
  await ui('a','answer',{seat:seats[0],requestId:waiting.id,approve:false})
  assert.match(await a,/Not approved/)
  await approve('b',seats[1])
  assert.match(await b,/delivered/)
  const repeated=input('a')
  const pending=(await ui('a','status')).waiting
  if(pending)await ui('a','answer',{seat:seats[0],requestId:pending.id,approve:false})
  assert.match(await repeated,/new frame/)
  assert.deepEqual(trace.filter(([, ,req])=>req.op==='text').map(([id])=>id),['b'])
})

test('background → view → background between polls retires the previous approval for that member',async t=>{
  const levels=new Map([['a','background'],['b','background']])
  const trace=[]
  const pool=desktopPool({
    botOf:id=>({id}),readOnly(){},hiveClearAccess(){},
    hiveDeskEpoch(id,reading){return reading||levels.get(id)==='background'?levels.get(id):undefined}
  },(_home,id)=>({
    ready:Promise.resolve({ready:true}),close(){},
    send:async req=>{trace.push([id,req.op]);return req.op==='frame'?{png:'iVBORw0KGgo='}:{ok:true}}
  }))
  t.after(()=>pool.dispose())
  const ui=(botId,op,req={})=>pool.desktop({botId,op,...req})
  const tool=(id,op)=>pool.tool({op,key:'Return'},{agent:{id}},
    ()=>({botId:id,groupId:null}),async()=>({attachmentId:id}))
  const approve=(id,{seat,waiting})=>ui(id,'answer',{seat,requestId:waiting.id,approve:true})
  for(const id of levels.keys()){
    await ui(id,'start')
    const frame=tool(id,'frame')
    await approve(id,await ui(id,'status'))
    assert.equal((await frame).attachment.attachmentId,id)
  }
  const a=tool('a','key'),b=tool('b','key')
  const stale=await ui('a','status'),other=await ui('b','status')
  for(const level of ['view','background']){
    pool.permissionsChanged('a')
    levels.set('a',level)
  }
  assert.equal((await approve('a',stale)).error,'expired')
  assert.match(await a,/Not approved/)
  await approve('b',other)
  assert.match(await b,/delivered/)
  assert.match(await tool('a','key'),/new frame/)
  assert.deepEqual(trace,[['a','frame'],['b','frame'],['b','key']])
})
