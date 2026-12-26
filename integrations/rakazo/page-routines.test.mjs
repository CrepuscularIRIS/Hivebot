import {test} from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {pageRunSchema,pageRoutines} from './page-routines.mjs'

function setup(t){
  const db=new DatabaseSync(':memory:')
  t.after(()=>db.close())
  db.exec("CREATE TABLE pages(id TEXT PRIMARY KEY);INSERT INTO pages VALUES ('p'),('other');"+pageRunSchema)
  const sid='s',bot={id:'bot',name:'Nova',model:'own'},calls=[]
  const rt={chatOf:()=>sid,botOf:id=>id===bot.id?bot:null,chatOwners:new Map([[sid,bot.id]]),groupVaultMask:()=>undefined}
  const task={id:'task',title:'Morning',prompt:'PRIVATE',status:'active',updatedAt:'now',target:{kind:'session',sessionId:sid}}
  const page={id:'p',version:1,selected:1,botId:bot.id}
  const service={run:async args=>{calls.push(args);return {id:task.id}}}
  const env={service,task,now:1}
  const make=()=>pageRoutines(rt,()=>env.service,async()=>env.task,()=>env.now)
  let handler=make()
  const invoke=(op,props={},check=()=>{})=>handler(db,page,{op,pageId:page.id,version:1,expected:1,routineId:task.id,...props},check,
    text=>text.replace('PRIVATE','***'))
  const preview=async()=>{
    const {clientNonce,revision,prompt}=await invoke('routine-preview')
    assert.equal(prompt,'***')
    return {clientNonce,revision,confirm:true}
  }
  return {restart:()=>{handler=make()},db,rt,bot,task,service,page,calls,env,invoke,preview,send:(...args)=>invoke('routine-run',...args)}
}

test('page tasks: only an active private task owned by the same bot can be offered',async t=>{
  for(const patch of [{groupId:'g'},{shared:true},{managed:true},{botId:'unknown'},{version:2}]){
    const f=setup(t)
    Object.assign(f.page,patch)
    await assert.rejects(f.preview())
  }
  for(const patch of [{target:{kind:'new'}},{target:{kind:'session',sessionId:'other'}},
    {status:'paused'},{status:'ended'},{mode:'script'},{computerPromptHash:'hash'}]){
    const f=setup(t)
    Object.assign(f.task,patch)
    await assert.rejects(f.preview())
  }
})

test('page tasks: cancellation, expiry and changed configuration make old approval unusable',async t=>{
  for(const change of [
    f=>f.task.title='Different',f=>f.task.prompt='Different',f=>f.task.status='paused',
    f=>f.bot.model='other',f=>f.page.version++,f=>f.env.now+=300001,f=>f.rt.chatOwners.clear(),
    f=>f.task.target.sessionId='other',f=>f.restart(),f=>f.page.id='other'
  ]){
    const f=setup(t),req=await f.preview()
    change(f)
    await assert.rejects(f.send(req))
    assert.deepEqual(f.calls,[])
  }
  const f=setup(t),req=await f.preview()
  await f.invoke('routine-dismiss',{clientNonce:req.clientNonce})
  await assert.rejects(f.send(req))
  assert.deepEqual(f.calls,[])
})

test('page tasks: consent, lease and server revision fenced, no caller prompt or target',async t=>{
  const f=setup(t)
  for(const patch of [{confirm:false},{revision:'b'.repeat(64)},{target:'other'},{prompt:'substitution'},{routineId:'other'}]){
    await assert.rejects(f.send({...await f.preview(),...patch}))
  }
  let n=0
  await assert.rejects(f.send(await f.preview(),()=>{if(++n===2)throw Error('lost lease')}))
  assert.deepEqual(f.calls,[])
})

test('page tasks: concurrent requests cannot duplicate, successful replay survives edition and restart but rechecks access',async t=>{
  const f=setup(t),req=await f.preview()
  const sent=await Promise.allSettled([f.send(req),f.send(req)])
  assert.ok(sent.some(r=>r.status==='fulfilled'))
  assert.deepEqual(f.calls,[{id:'task'}])
  f.page.version=2
  f.restart()
  assert.deepEqual(await f.send(req),{delivered:true})
  assert.ok(!JSON.stringify(f.db.prepare('SELECT * FROM page_runs').all()).includes('PRIVATE'))
  f.rt.chatOwners.clear()
  await assert.rejects(f.send(req))
  assert.equal(f.calls.length,1)
})

test('page tasks: ambiguous transport failure stays reserved across a restart',async t=>{
  const f=setup(t),req=await f.preview()
  let sent=0
  f.service.run=async()=>{sent++;throw Error('network after admission')}
  await assert.rejects(f.send(req),/unconfirmed/)
  f.restart()
  await assert.rejects(f.send(req),/unconfirmed/)
  assert.equal(sent,1)
})
