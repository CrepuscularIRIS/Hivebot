import {test} from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {randomUUID} from 'node:crypto'
import {mkdtempSync,rmSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {draftTask,eventTasks,read,write,schema} from './event-only.mjs'

function setup(t){
  const home=mkdtempSync(join(tmpdir(),'event-'))
  const db=new DatabaseSync(join(home,'hive-pages.sqlite'))
  db.exec(schema)
  const previous=process.env.DS_BOT_APP
  process.env.DS_BOT_APP='1'
  t.after(()=>{
    if(previous===undefined)delete process.env.DS_BOT_APP
    else process.env.DS_BOT_APP=previous
    db.close()
    rmSync(home,{recursive:true,force:true})
  })
  const id='event-'+randomUUID(),sid='private',bot={id:'a',name:'Lead'}
  const messages=[],dsh={catalog:async()=>[{id:'timed'}],run:async req=>req}
  const state={flush:true,agent:{session:{},followup:m=>messages.push(m),whenIdle:async()=>{}}}
  const rt={home,botOf:id=>bot.id===id?bot:null,chatOf:()=>sid,chatOwners:new Map([[sid,bot.id]]),
    withSessionLease:async(sid,fn)=>fn(),resolveAgent:async()=>state.agent,groupVaultMask:()=>null,
    hivePageStore:()=>({withEventRows:f=>f(db)}),teamWriteLease:()=>1,assertTeamWriteLease:()=>{}}
  const redact=s=>s.replaceAll('sensitive','***')
  const draft={title:'Review',prompt:'Explain',botId:'a'}
  const task={...draftTask(rt,id,draft,redact),updatedAt:'2026-01-01T00:00:00.000Z'}
  write(db,{id,sid,task,version:'v',status:'waiting'})
  const delivery=async()=>({frame:({prompt})=>'Instruction: '+prompt,create:m=>({...m,id:randomUUID()}),flush:async()=>state.flush})
  const local=eventTasks(rt,()=>dsh,new Set(),redact,delivery)
  return {local,rt,id,sid,task,draft,redact,messages,state,db}
}
test('only a private, unmasked bot prompt can become an event draft',t=>{
  const {rt,id,draft,redact}=setup(t)
  for(const change of [{title:''},{prompt:'sensitive'},{botId:'b'},{title:'x'.repeat(121)}])
    assert.throws(()=>draftTask(rt,id,{...draft,...change},redact))
  assert.throws(()=>draftTask(rt,'timed',draft,redact))
  rt.groupOwners=new Map([['private','room']])
  assert.throws(()=>draftTask(rt,id,draft,redact))
})
test('timed tasks stay native, local history paginates, remote and stale edits denied',async t=>{
  const {local,id,sid,task}=setup(t)
  const service=local.service()
  assert.equal(service,local.service())
  assert.deepEqual(await service.catalog(),[{id:'timed'},task])
  const view={available:true,tasks:[{id:'timed'}]}
  assert.deepEqual(local.project(view,x=>x).tasks,[...view.tasks,task])
  assert.equal(view.tasks.length,1)
  process.env.DS_BOT_APP='0'
  assert.equal(local.project(view,x=>x),view)
  process.env.DS_BOT_APP='1'
  assert.deepEqual(await service.run({id:'timed'}),{id:'timed'})
  assert.throws(()=>local.manage({id,sessionId:sid},true,true))
  assert.throws(()=>local.manage({id,sessionId:'other'},false,true))
  assert.throws(()=>service.edit({id,action:'update',patch:{title:'wrong'}}))
  assert.throws(()=>service.edit({id,action:'update',patch:{timing:{}},expectedUpdatedAt:task.updatedAt}))
  for(let n=0;n<3;n++)assert.equal((await service.run({id})).id,id)
  const page=service.history({id,limit:2})
  assert.equal(page.records.length,2)
  assert.equal(service.history({id,limit:2,before:page.nextBefore}).records.length,1)
  local.manage({id,sessionId:sid,active:false},false,false)
  await assert.rejects(service.run({id}))
  local.manage({id,sessionId:sid},false,true)
  assert.deepEqual(local.list(),[])
})
test('revocation and simultaneous changes cannot wake a different session',async t=>{
  const {rt,id,local,messages,sid}=setup(t)
  await assert.rejects(local.send(id,'payload',()=>{throw Error('off')}),/off/)
  rt.resolveAgent=async()=>{
    assert.throws(()=>local.manage({id,sessionId:sid},false,true))
    rt.chatOwners.clear()
    return {followup:()=>assert.fail('changed session'),whenIdle:async()=>{}}
  }
  await assert.rejects(local.send(id,'payload',()=>{}))
  assert.equal(messages.length,0)
})
test('in-flight delivery locks its task and needs durable session acknowledgement',async t=>{
  const {id,state,local,messages,db}=setup(t)
  let release
  state.agent.whenIdle=()=>new Promise(resolve=>{release=resolve})
  const service=local.service()
  await local.send(id,'extra',()=>{})
  assert.equal((await service.run({id})).code,'schedule_execution_pending')
  assert.equal(messages[0].source.kind,'schedule')
  assert.match(messages[0].content[0].text,/source_input_json: "extra"/)
  release()
  await Promise.resolve()
  state.flush=false
  await assert.rejects(local.send(id,'more',()=>{}),/not acknowledged/)
  assert.equal(read(db,id).records.length,1)
})
