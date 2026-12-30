import { strict as assert } from 'node:assert'
import test from 'node:test'
import { candidates, finish, followupId, nextCall, lifetime, watchMicrophone, confirmVoiceInput } from './call-state.mjs'

const time=12345678
const roster={ready:true,bots:[{id:'lead',sessionId:'dm'}],questions:{
  dm:{id:'card',question:'Review now?',askedAt:time},
  group:{id:'group',question:'Should not ring',askedAt:time},
}}
const prefs={enabled:true, muted:{}}
const on={lead:time-1}
const empty={history:[],ringing:null}
const ready=candidates(roster,on,prefs,time)
test('only new direct questions enter an open voice session, independently of ringing',()=>{
  const joined={since:time-1,ref:'older'}
  assert.equal(followupId(roster,'dm',joined,time+lifetime),'card')
  assert.equal(nextCall(empty,ready,'dm',time).history[0].result,'inCall')
  for (const result of [
    followupId(roster,'group',joined,time),
    followupId(roster,'dm',{since:time},time),
    followupId(roster,'dm',{...joined,ref:'card'},time),
    followupId(roster,'dm',joined,time-1),
    followupId({...roster,readOnly:true},'dm',joined,time),
    followupId({...roster,ready:false},'dm',joined,time),
    followupId({...roster,bots:[]},'dm',joined,time),
  ]) assert.equal(result,null)
})
test('busy bursts stop at the end of the queue even when history is capped',()=>{
  const burst=Array.from({length:45},(_,i)=>({...ready[0],ref:'card-'+i}))
  let state=empty
  for (const card of burst) {
    state=nextCall(state,burst,'other',time)
    assert.equal(state.history[0].ref,card.ref)
  }
  assert.equal(state.history.length,40)
  assert.equal(nextCall(state,burst,null,time),state)
  const later={...ready[0],time:time+lifetime,until:time+2*lifetime}
  assert.equal(nextCall(state,[later],'other',later.time).seen.size,1)
})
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
test('a repeated question ID is local to its Bot and session, even after reload',()=>{
  const call = ready[0]
  const done = finish(nextCall(empty, ready, null, time), 'declined')
  for (const state of [done, {history:done.history, ringing:null}]) {
    for (const other of [{...call, botId:'worker', part:'task'}, {...call, part:'new-part'}]) {
      const promoted = nextCall(state, [call, other], null, time)
      assert.equal(promoted.ringing, other)
      const both = finish(promoted, 'accepted')
      assert.equal(nextCall(both, [call,other], null, time), both)
    }
  }
})
test('mic removal or recorder failure stops once, while normal completion never reports a loss',()=>{
  for (const first of ['ended','error','stop','cancel']) {
    const track = new EventTarget(), recorder = new EventTarget()
    let losses=0
    const release=watchMicrophone({getAudioTracks:()=>[track]},recorder,()=>losses++)
    if(first==='cancel') release()
    else (first==='ended'?track:recorder).dispatchEvent(new Event(first))
    assert.equal(losses, first==='cancel'?0:1)
    recorder.dispatchEvent(new Event('stop'))
    track.dispatchEvent(new Event('ended'))
    assert.equal(losses, first==='cancel'?0:1)
    release()
  }
})
test('an unavailable input cannot start a recording',()=>{
  for (const tracks of [[],[{readyState:'ended'}]])
    assert.throws(()=>watchMicrophone({getAudioTracks:()=>tracks},{},()=>{}), {kind:'disconnected'})
})
test('never redirect an utterance after a recognizer or language change',async()=>{
  const provider={id:'local',location:'host-local'}
  const selection={mode:'auto',providerId:null,language:'en'}
  const catalog={selection}
  const ready={usable:true,provider,catalog}
  assert.equal(await confirmVoiceInput(catalog,provider,async()=>ready),'local')
  for (const refresh of [
    async()=>({...ready,provider:{id:'remote'}}),
    async()=>({...ready,provider:{...provider,location:'cloud'}}),
    async()=>({...ready,catalog:{selection:{...selection,language:'zh'}}}),
    async()=>({...ready,usable:false}),
    async()=>{throw Error('catalog offline')},
  ]) await assert.rejects(confirmVoiceInput(catalog,provider,refresh),{kind:'input-changed'})
  const controller=new AbortController()
  await assert.rejects(confirmVoiceInput(catalog,provider,async()=>{
    controller.abort()
    return ready
  },controller.signal),{name:'AbortError'})
})
