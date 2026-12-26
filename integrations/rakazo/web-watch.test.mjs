import assert from 'node:assert/strict'
import test from 'node:test'
import {webChecks} from './web-watch.mjs'

const event={kind:'http',url:'https://Example.org',everyMinutes:5}
const clean=s=>s.replaceAll('MASK-ME','***')
const kit={RoutineWatchSchema:{safeParse:data=>({success:true,data})}}
const reader={isBlockedHostname:()=>false,urlSite:url=>new URL(url).hostname,
  RoutineWatchError:class extends Error{},RoutineWatchRetry:class extends Error{}}

test('review normalizes the public address, refuses extra arguments, credentials, unsafe input and masked fields',()=>{
  const {config}=webChecks(kit,{reader})
  assert.deepEqual(config(event,clean),{...event,url:'https://example.org/'})
  for(const url of ['https://example.org/?access_token=123','https://example.org/?x-amz-signature=x',
    'https://example.org/?aPi%4bey=key','https://example.org/#x','https://example.org/\u202ex',
    'http://example.org','https://example.org/\\private','https://example.org/MASK-ME']){
    assert.throws(()=>config({...event,url},clean),{eventCode:'web-input'})
  }
  for(const change of [{headers:{}},{method:'GET'},{kind:'files'},{everyMinutes:5.3},{track:['MASK-ME']}]){
    assert.throws(()=>config({...event,...change},clean),{eventCode:'web-input'})
  }
})
test('transport refusal and transient error never echo sensitive details',async()=>{
  for(const [error,code] of [[new reader.RoutineWatchRetry('MASK-ME'),'web-retry'],
    [new reader.RoutineWatchError('MASK-ME'),'web-denied'],[new TypeError('MASK-ME'),'web-denied']]){
    const client=webChecks(kit,{reader:{...reader,readHttp:async()=>{throw error}}})
    await assert.rejects(client.inspect(event,null,new Date(),'task',clean),
      e=>e.eventCode===code&&!e.message.includes('MASK-ME'))
  }
})
test('an aborted desktop never invokes a reader',async()=>{
  let calls=0
  const client=webChecks(kit,{reader:{...reader,readHttp:async()=>calls++},signal:AbortSignal.abort()})
  await assert.rejects(client.inspect(event,null,new Date(),'task',clean),{name:'AbortError'})
  assert.equal(calls,0)
})
test('product detail is masked and persisted state omits descriptive page fields',async()=>{
  const value={availability:'available',lastKnownAvailability:'available',productName:'MASK-ME'}
  const client=webChecks(kit,{reader:{...reader,checkRestockPage:async()=>value,
    compareRestockObservation:()=>({changed:true,state:{restock:value,detail:'MASK-ME'}})}})
  const out=await client.inspect({...event,kind:'restock'},null,new Date(),'task',clean)
  assert.equal(out.detail,'***')
  assert.equal(out.state.restock.availability,'available')
  assert.doesNotMatch(JSON.stringify(out),/MASK-ME|productName/)
})
