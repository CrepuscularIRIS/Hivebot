// Installed DS-Bot dispatcher, local fixture roster and a counted delivery boundary.
import assert from 'node:assert/strict'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
process.env.DS_BOT_APP='1'
const moduleAt = name => import(pathToFileURL(resolve(process.argv[2], name)))
const {install}=await moduleAt('channel.js')
const {failureScope}=await moduleAt('run-retry.mjs')

const room={id:'r',members:['lead'],sessions:{lead:'g'},seq:4}
const lead={id:'lead',failures:{}}
const state={bots:{lead},rooms:{r:room},agents:{},questions:{},views:{}}
let sends=0, latest=3, writes=0, beforeQueue=()=>{}
const rt={
  state,own:(map,id)=>Object.hasOwn(map,id)?map[id]:undefined,
  ctx:{on(){},effect(){},sessions:{async flush(){}}},
  groupOwners:new Map([['g',{roomId:'r'}]]),pastOwners:new Map(),taskOwners:new Map(),
  selfOf:id=>id==='g'?'lead':id,
  botOf:id=>state.bots[id],roomOf:id=>state.rooms[id],chatOf:id=>id,phoneServe(){},
  live:new Map(),latestTurnOf:()=>latest,
  refresh:async()=>{},readOnly:()=>undefined,load:async()=>{},save:async()=>{writes++},
  async resumeBot(bot,{retryGuard}){
    assert.equal(bot,lead)
    await new Promise(resolve=>setImmediate(resolve))
    beforeQueue()
    if(retryGuard())sends++
  },
}
install(rt)
const call=(body,meta)=>rt.channelCall('resume', body, undefined,meta)
function start(id='lead',origin='user',partial=false,tools=0,code='SERVER'){
  const scope=failureScope(rt,id,origin,partial,tools,code)
  lead.failures[id]={turn:3,code,at:111,retryScope:scope}
  return {botId:'lead',sessionId:id,runId:scope.id,...(id==='g'?{roomId:'r'}:{})}
}
async function refused(req,meta) {
  const n=sends
  const result=await call(req,meta)
  assert.equal(result.ok,false,JSON.stringify(result))
  assert.ok(['bot/stale','bot/refused','bot/read-only','bot/not-found'].includes(result.error.code),JSON.stringify(result))
  assert.equal(sends,n)
}

const one=start()
for(const patch of [{runId:undefined},{runId:'old'},{botId:'other'},{sessionId:'other'},{roomId:'r'}])
  await refused({...one,...patch})
lead.blocked={code:'AUTH',sessionId:'lead',at:111}
await refused({...one,blockedAt:111})
delete lead.blocked
lead.failures.lead.retryScope.owner='wrong'
await refused(one)
lead.failures.lead.retryScope.owner='lead'
await refused(one,true)
await refused(one,{validatePageAsk:()=>true})
rt.readOnly=()=> 'Read only'
await refused(one)
rt.readOnly=()=>undefined
state.questions.lead={id:'q'}
await refused(one)
delete state.questions.lead
state.views.lead={id:'v'}
await refused(one)
delete state.views.lead
rt.live.set('lead',{turn:4})
await refused(one)
rt.live.clear()
latest=4
await refused(one)
latest=3
for(const args of [['routine'],['helper'],['user',true],['user',false,1],['user',false,0,'INPUT_CONTENT_BLOCKED']])
  await refused(start('lead',...args))
assert.equal(writes,0)
const next=start()
await refused(one)
const pair=await Promise.all([call(next),call(next)])
assert.equal(pair[0].ok,true,JSON.stringify(pair[0]))
assert.ok(pair[0].value.runId)
assert.deepEqual(pair[0],pair[1])
assert.equal(sends,1)
assert.equal(writes,1)
await refused(next)
const group=start('g')
room.seq++
await refused(group)
const newer=start('g')
beforeQueue=()=>room.seq++
await refused(newer)
beforeQueue=()=>{}
assert.equal((await call(start('g'))).ok,true)
assert.equal(sends,2)
const storage=start()
const normal=rt.save
rt.save=async()=>{throw Error('test unavailable')}
const error=await call(storage)
assert.equal(error.ok,false)
assert.equal(sends,2)
rt.save=normal
assert.equal((await call(storage)).ok,true)
assert.equal(sends,3)
console.log('PASS installed dispatcher: only current local failure, owner, session, busy, read-only, question, form, stale and non-user cases')
console.log('PASS two concurrent calls one delivery and receipt, duplicate refused, group sequence before and during delivery, retry after storage failure')
