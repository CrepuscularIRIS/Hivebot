import assert from 'node:assert/strict'
import {test} from 'node:test'
import {routines,replyAnchor} from './routines.mjs'

function fixture(){
  const task={id:'task',target:{kind:'session',sessionId:'s'},title:'Title',prompt:'Private',
    updatedAt:'2026-12-26T00:00:00.000Z',status:'active'}
  const seen=[]
  const service={
    edit:async req=>{seen.push(req);return task},
    run:async req=>{seen.push(req);return task},
    history:async req=>({records:[{messageId:'a',deliveredAt:'today',scheduledAt:'yesterday',
      targetSessionId:'s',prompt:'Never return this text'},{messageId:'b',targetSessionId:'old'}],nextBefore:'b',earlierRecordsPruned:true})
  }
  const handler=routines({getService:()=>service,view:async()=>({tasks:[]}),teamTask:async id=>id===task.id?task:null,
    timing:when=>when,ownerOf:s=>s==='s',mask:()=>s=>s==='Private'?'***':s,locate:async()=>'event:4'})
  const run=(req,check=()=>{})=>handler({id:'task',sessionId:'s',updatedAt:task.updatedAt,...req},check)
  return {task,service,seen,run}
}
test('routines: current target and lease required, no arbitrary target or protected prompt replacement',async()=>{
  const {run,seen,task}=fixture()
  const change={action:'edit',title:'After',target:'other'}
  for(const bad of [{sessionId:'old'},{id:'bad'},{updatedAt:'stale'},{title:' '},{prompt:'unmask'}])
    await assert.rejects(run({...change,...bad}))
  let calls=0
  await assert.rejects(run(change,()=>{if(++calls===2)throw Error('lost lease')}))
  await run({...change,title:'Title'})
  assert.deepEqual(seen,[])
  await run(change)
  assert.deepEqual(seen,[{action:'update',id:'task',expectedUpdatedAt:task.updatedAt,patch:{title:'After'}}])
})
test('routines: duplicate confirmed requests, competing run, DSH admission floor and stale edit',async()=>{
  const {run,seen,task,service}=fixture()
  const args={action:'run',confirm:true,clientNonce:'real-run-request-001'}
  await assert.rejects(run({...args,confirm:false}))
  await assert.rejects(run({...args,clientNonce:''}))
  task.status='paused'
  await assert.rejects(run(args))
  task.status='active'
  const outcomes=await Promise.allSettled([run(args),run(args)])
  assert.equal(outcomes.filter(r=>r.status==='fulfilled').length,1)
  assert.deepEqual(await run(args),{ok:true})
  assert.deepEqual(seen,[{id:'task'}])
  service.run=async()=>({code:'schedule_execution_pending'})
  await assert.rejects(run({...args,clientNonce:'real-run-request-002'}),/Already running/)
  service.edit=async()=>({code:'schedule_conflict'})
  await assert.rejects(run({action:'edit',title:'Changed'}))
})
test('routines: receipt history omits stored prompts, cannot locate a different delivery or past session',async()=>{
  const {run}=fixture()
  const page=await run({action:'history'})
  assert.ok(page.earlier)
  assert.equal(page.nextBefore,'b')
  assert.deepEqual(page.records[0],{messageId:'a',scheduledAt:'yesterday',deliveredAt:'today',current:true})
  assert.ok(!JSON.stringify(page).includes('Never return'))
  for(const messageId of ['b','unrelated'])await assert.rejects(run({action:'locate',messageId}))
  assert.equal((await run({action:'locate',messageId:'a'})).messageId,'event:4')
})
test('routines: jump to last visible reply in the same turn only, never to a later prompt or hidden exchange',async()=>{
  const events=[{type:'user/message',data:{id:'a',source:{kind:'schedule'}}},
    {type:'assistant/message',seq:2},{type:'assistant/message',seq:3},
    {type:'user/message',data:{id:'b',source:{kind:'schedule'}}},
    {type:'turn/start'},{type:'assistant/message',seq:5}]
  const rt={readSessionEvidence:async()=>({status:'ok',events}),state:{},displayItems:()=>[
    {kind:'bot',seq:2,text:'Result',turn:1},{kind:'bot',seq:5,text:'Other',turn:2}]}
  assert.equal(await replyAnchor(rt,'s','a'),'event:2')
  assert.equal(await replyAnchor(rt,'s','b'),null)
  rt.state.exchangeTurns={s:[1]}
  assert.equal(await replyAnchor(rt,'s','a'),null)
})
