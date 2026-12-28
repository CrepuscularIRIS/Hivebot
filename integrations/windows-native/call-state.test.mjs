import { strict as assert } from 'node:assert'
import test from 'node:test'
import { candidates, finish, nextCall, lifetime } from './call-state.mjs'

const time=12345678
const roster={ready:true,bots:[{id:'lead',sessionId:'dm'}],questions:{
  dm:{id:'card',question:'Review now?',askedAt:time},
  group:{id:'group',question:'Should not ring',askedAt:time},
}}
const prefs={enabled:true, muted:{}}
const on={lead:time-1}
const empty={history:[],ringing:null}
const ready=candidates(roster,on,prefs,time)
test('fresh, explicitly enabled direct questions only',()=>{
  assert.equal(ready.length,1)
  assert.equal(ready[0].part,'dm')
  for (const result of [candidates(roster,{},prefs,time),candidates(roster,{lead:time},prefs,time),
    candidates(roster,on,prefs,time+lifetime),candidates({...roster,readOnly:true},on,prefs,time),
    candidates(roster,on,{enabled:true,muted:{lead:true}},time),candidates(roster,on,{...prefs,enabled:false},time)])
    assert.deepEqual(result,[])
})
test('answer or decline once, never retain question text',()=>{
  const ringing=nextCall(empty,ready,null,time)
  for (const result of ['accepted','declined']) {
    const settled=finish(ringing,result)
    assert.equal(settled.history[0].result,result)
    assert.equal(nextCall(settled,ready,null,time),settled)
    assert.ok(!JSON.stringify(settled).includes('Review now'))
  }
})
test('expired, revoked, superseded and busy calls never open audio',()=>{
  const ringing=nextCall(empty,ready,null,time)
  assert.equal(nextCall(ringing,[],null,time+lifetime).history[0].result,'missed')
  assert.equal(nextCall(ringing,[],null,time).history[0].result,'closed')
  assert.equal(nextCall(ringing,[{...ready[0],part:'other'}],null,time).history[0].result,'closed')
  assert.equal(nextCall(empty,ready,'another',time).history[0].result,'busy')
})
