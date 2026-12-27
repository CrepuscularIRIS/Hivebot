// Load the installed dispatcher, supplying only an in-memory roster, model queue and store.
import assert from 'node:assert/strict'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
process.env.DS_BOT_APP='1'
const {install}=await import(pathToFileURL(resolve(process.argv[2],'channel.js')))
const pending={id:'current',callId:'call',question:'Pick',options:[{label:'Yes'},{label:'No'}]}
const state={bots:{},rooms:{},agents:{},questions:{a:pending},views:{a:{id:'form'}}}
const closed=[],queued=[]
const rt={
  state,own:(map,id)=>Object.hasOwn(map,id)?map[id]:undefined,
  ctx:{on(){},effect(){},sessions:{async flush(){}}},
  pastOwners:new Map(),taskOwners:new Map(),botOf(){},phoneServe(){},
  refresh:async()=>{},readOnly:()=>undefined,load:async()=>{},save:async()=>{},
  ensureCapabilities:async()=>{},resolveAgent:async()=>({session:{},followup:item=>queued.push(item)}),
  closeCard:(id,card,outcome)=>closed.push([id,card.id,outcome]),
}
install(rt)
const call=(endpoint,data)=>rt.channelCall(endpoint,{sessionId:'a',...data})
for(const [kind,id] of [['question','current'],['view','form']]){
  const key=kind+'Id'
  for(const data of [{},{[key]:'earlier'},{[key]:id,sessionId:'b'},{[key]:null}]){
    assert.equal((await call('dismiss-'+kind,data)).error.code,'bot/stale')
  }
  rt.readOnly=()=> 'Read only'
  assert.equal((await call('dismiss-'+kind,{[key]:id})).error.code,'bot/read-only')
  rt.readOnly=()=>undefined
  assert.equal(state[kind+'s'].a.id,id)
}
assert.equal(closed.length,0)
const answer={questionId:pending.id,answer:{selected:['Yes']}}
assert.equal((await call('answer-question',{...answer,sessionId:'b'})).error.code,'bot/stale')
assert.equal((await call('answer-question',{...answer,answer:{custom:'No'}})).error.code,'bot/invalid')
assert.equal((await call('answer-question',{...answer,answer:{selected:['Yes','No']}})).error.code,'bot/invalid')
rt.readOnly=()=> 'Read only'
assert.equal((await call('answer-question',answer)).error.code,'bot/read-only')
rt.readOnly=()=>undefined
assert.equal(queued.length,0)
const pair=await Promise.all([call('answer-question',answer),call('answer-question',answer)])
assert.equal(pair.filter(r=>r.ok).length,1,JSON.stringify(pair))
assert.equal(pair.find(r=>!r.ok).error.code,'bot/stale')
assert.equal(queued.length,1)
assert.equal(state.questions.a,undefined)
assert.equal((await call('dismiss-view',{viewId:'form'})).ok,true)
assert.equal((await call('dismiss-view',{viewId:'form'})).error.code,'bot/stale')
assert.deepEqual(closed,[['a','form','dismissed']])
console.log('PASS installed dispatcher, read-only, cross-session and delayed requests refused, one queued reply and one closed view')
