import assert from 'node:assert/strict'
import {test} from 'node:test'
import {update,valid,LIMIT} from './message-pins.mjs'

const pin = (n, sessionId='a')=>({messageId:'event:'+n,role:'prompt',sessionId,pinned:true})
test('message pins are part and role scoped, text free, idempotent and newest first',()=>{
  const first = update([],{...pin(1),text:'do not persist'},100)
  const both = update(first,pin(1,'b'),101)
  const three = update(both,{...pin(1),role:'response'},102)
  assert.equal(three.length,3)
  assert.equal(update(three,pin(1),103),three)
  assert.deepEqual(update(three,{...pin(1),pinned:false},104),three.slice(0,2))
  assert.equal(update(three,{...pin(3),pinned:false},105),three)
  assert.deepEqual(Object.keys(first[0]).sort(),['at','messageId','role','sessionId'])
  assert.deepEqual(update(first,pin(2),100).map(p=>p.messageId),['event:2','event:1'])
})
test('21st pin rejected without eviction, repeat and removal allowed at capacity',()=>{
  let pins=[]
  for (let i=0;i<20;i++) pins=update(pins,pin(i),i)
  assert.equal(pins.length,LIMIT)
  assert.throws(()=>update(pins,pin(20),50),/Unpin/)
  assert.equal(update(pins,pin(4),51),pins)
  pins=update(pins,{...pin(4),pinned:false},52)
  assert.equal(update(pins,pin(20),53)[0].messageId,'event:20')
})
test('exclude unstable ids, role confusion and unsupported sources',()=>{
  assert.ok(valid(pin(0),true))
  const line = {...pin(1),messageId:'line:2',role:'response'}
  assert.ok(valid(line,true))
  assert.ok(!valid(line,false))
  assert.ok(!valid({...line,role:'prompt'},true))
  for (const messageId of [undefined,'event:01','event:-1','event:1a','line:0','event:1.4','post:2','event:9007199254740993']) {
    assert.ok(!valid({...pin(1),messageId},false))
  }
  assert.ok(!valid({...pin(1),role:'tool'},false))
})
