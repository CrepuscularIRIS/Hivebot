import {test} from 'node:test'
import assert from 'node:assert/strict'
import {routines} from './routines.mjs'

function fixture(){
  const start=Date.parse('2026-12-25T12:10:00Z')
  const events=[
    {type:'turn/start',data:{turn:9},time:start},
    {type:'user/message',data:{source:{kind:'runtime-context'}}},
    {type:'user/message',data:{source:{kind:'schedule'},id:'mid',
      content:[{type:'text',text:'[SCHEDULE REMINDER]\nThis is a scheduled message from the user\nschedule_id_json: "task"\noccurrence_at: now\nreminder_prompt_json: "PRIVATE"'}]}}
  ]
  const calls=[],limits=[]
  const agent={session:{snapshotEvents:()=>events},status:'running',cancel:(...args)=>calls.push(args)}
  const rt={liveAgent:()=>agent,chatOf:()=> 'sid',chatOwners:new Map([['sid','bot']]),live:new Map([['sid',{turn:9}]]),
    readSessionEvidence:async()=>({status:'ok',events}),state:{},displayItems:()=>[]}
  const record={targetSessionId:'sid',messageId:'mid',scheduledAt:'2026-12-25T12:00:00Z',deliveredAt:'2026-12-25T12:00:01Z'}
  const service={history:async args=>{limits.push(args.limit);return {records:[record]}}}
  const kit={routineHistoryPage:(id,before)=>({limit:before?20:5}),routineRunAt:r=>r.startedAt,
    routineRunLateness:r=>({unit:'minutes',count:(Date.parse(r.startedAt)-Date.parse(r.lateSince))/60000}),
    formatCompactDuration:n=>n+'ms'}
  const handler=routines({getService:()=>service,runtime:rt,kit,teamTask:async()=>({target:{kind:'session',sessionId:'sid'}}),
    ownerOf:()=>true})
  const request=(action,extra={},check=()=>{})=>handler({action,id:'task',sessionId:'sid',...extra},check)
  const row=async opts=>(await request('history',opts)).records[0]
  const stop=(opts,check)=>request('stop',{messageId:'mid',turn:9,confirm:true,...opts},check)
  const end=reason=>events.push({type:'turn/end',time:start+123,data:{turn:9,reason}})
  return {events,record,rt,row,stop,agent,calls,limits,end}
}

test('routine history: only the exact current run stops, explicit confirmation and lease required, queue retained',async()=>{
  const {row,stop,limits,calls}=fixture()
  assert.equal((await row()).canStop,true)
  assert.equal((await row({before:'last'})).late,undefined)
  assert.deepEqual(limits,[5,20])
  for(const bad of [{turn:8},{turn:'9'},{confirm:false},{messageId:'other'},{id:'other'},{sessionId:'old'}])
    await assert.rejects(stop(bad))
  let checks=0
  await assert.rejects(stop({},()=>{if(++checks===2)throw Error('lease lost')}))
  assert.deepEqual(calls,[])
  assert.deepEqual(await stop(),{requested:true})
  assert.deepEqual(calls,[[{kind:'user'},{keepInbox:true}]])
})

test('routine history: never interrupt another target, newer prompt, merged batch or idle agent',async()=>{
  for(const change of [
    f=>f.rt.chatOwners.clear(),f=>f.rt.live.clear(),f=>f.agent.status='idle',
    f=>f.rt.chatOf=()=> 'other',f=>f.record.targetSessionId='old',
    f=>f.events.push({type:'turn/start',data:{turn:10}}),
    f=>f.events.push({type:'user/message',data:{source:{kind:'user'}}}),
    f=>f.events[2].data.content[0].text='[SCHEDULE REMINDER BATCH]\nreminders_json: [{"schedule_id":"task"},{"schedule_id":"other"}]',
    f=>f.events[2].data.source.kind='user',f=>f.end({kind:'completed'})
  ]){
    const f=fixture()
    change(f)
    assert.ok(!(await f.row()).canStop)
    await assert.rejects(f.stop())
    assert.deepEqual(f.calls,[])
  }
})

test('routine history: terminal outcomes and sanitized failures are separate from delivery',async()=>{
  for(const [reason,state] of [
    [{kind:'completed'},'silent'],[{kind:'aborted',reason:{kind:'user'}},'stopped'],
    [{kind:'aborted',reason:{kind:'hook'}},'interrupted'],[{kind:'interrupted'},'interrupted'],
    [{kind:'max-tokens'},'truncated'],[{kind:'blocked'},'blocked'],
    [{kind:'error',error:{status:401,message:'PRIVATE',requestId:'PRIVATE'}},'failed']
  ]){
    const f=fixture()
    f.end(reason)
    const row=await f.row()
    assert.equal(row.state,state)
    assert.equal(row.duration,'123ms')
    if(state==='failed')assert.equal(row.failure,'auth')
    assert.ok(!JSON.stringify(row).includes('PRIVATE'))
    await assert.rejects(f.stop())
  }
  const f=fixture()
  f.end({kind:'completed'})
  f.rt.displayItems=()=>[{kind:'bot',turn:9,text:'PRIVATE'}]
  assert.equal((await f.row()).state,'completed')
  f.rt.state.exchangeTurns={sid:[9]}
  assert.equal((await f.row()).state,undefined)
})

test('routine history: a schedule change notice and clock are context, a second real reminder disables stop',async()=>{
  const f=fixture()
  // The packaged host binds the original isScheduleChangeNotice and isContextOnlySource.
  f.rt.hiveRoutineContext=msg=>msg.source.kind==='schedule'
    ? msg.content[0].text.startsWith('[SCHEDULE CHANGE]\n') : ['time-context','runtime-context'].includes(msg.source.kind)
  f.events.splice(1,0,{type:'user/message',data:{source:{kind:'time-context'}}},
    {type:'user/message',data:{id:'notice',source:{kind:'schedule'},content:[{type:'text',text:'[SCHEDULE CHANGE]\nnew'}]}})
  assert.equal((await f.row()).state,'running')
  f.events.push({type:'user/message',data:{id:'other',source:{kind:'schedule'},content:[{type:'text',text:'[SCHEDULE REMINDER]\nother'}]}})
  assert.equal((await f.row()).state,'shared')
  await assert.rejects(f.stop())
  assert.deepEqual(f.calls,[])
})

test('routine history: recheck the live session after reading the receipt even when the cached turn still matches',async()=>{
  const f=fixture()
  f.agent.session.snapshotEvents=()=>[...f.events,{type:'turn/end',data:{turn:9,reason:{kind:'completed'}}},
    {type:'turn/start',data:{turn:10}},{type:'user/message',data:{id:'regular',source:{kind:'user'}}}]
  await assert.rejects(f.stop())
  assert.deepEqual(f.calls,[])
})

test('routine history: late threshold only for recurring timer ticks, not manual sends',async()=>{
  const f=fixture()
  f.record.scheduledAt='2026-12-25T11:55:00Z'
  assert.equal((await f.row()).late,undefined)
  f.events[2].data.content[0].text='[SCHEDULE REMINDER BATCH]\nreminders_json: [{"schedule_id":"task"}]'
  assert.deepEqual((await f.row()).late,{unit:'minutes',count:15})
  f.record.scheduledAt='2026-12-25T11:55:00.001Z'
  assert.equal((await f.row()).late,undefined)
  assert.equal((await f.row()).canStop,true)
})
