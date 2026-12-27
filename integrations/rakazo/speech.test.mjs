import test from 'node:test'
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {channel,newReply,quoteKey,speechText} from './speech.mjs'
import {localClip} from './speech-local.mjs'

test('quote selection chord respects editors, IME, consumed and modified shortcuts',()=>{
  const e={ctrlKey:true,key:'l'}
  assert.equal(quoteKey(e),true)
  assert.equal(quoteKey({metaKey:true,key:'L'},true),true)
  for (const blocked of [{target:{closest:()=>true}},{keyCode:229},{isComposing:true},{repeat:true},
    {defaultPrevented:true},{key:'q'},{shiftKey:true},{altKey:true},{metaKey:true}]) {
    assert.ok(!quoteKey({...e,...blocked}))
  }
})

test('drop code and link destinations, retain the readable labels and row boundaries',()=>{
  assert.equal(speechText('Look at [this](https://example.test) and `file.txt`.'),'Look at this and file.txt.')
  assert.equal(speechText('```ts\nnever read these lines\n```'),' . (a TypeScript code block)'.trim())
  assert.equal(speechText('```py\nprivate\n```',true),'。Python代码块')
  assert.equal(speechText('✨'),'')
  assert.equal(speechText('开会时间。'),'开会时间。')
  assert.equal(speechText('|Item|Count|\n|--|--|\n|Book|2|'),'Item, Count. Book, 2')
})

test('one speaker, stop during a call, no stale error from a replaced reader',async()=>{
  const c=channel()
  const errors=[],seen=[]
  const off=c.subscribe(()=>seen.push(c.key()))
  let done,one,two
  const first=c.start('one',signal=>{
    one=signal
    return new Promise(resolve=>{done=resolve})
  },()=>errors.push('old'))
  const second=c.start('two',signal=>{
    two=signal
    return new Promise(resolve=>signal.addEventListener('abort',()=>resolve('aborted')))
  },()=>errors.push('new'))
  assert.ok(one.aborted)
  done('failed')
  await first
  assert.equal(c.key(),'two')
  assert.ok(!two.aborted)
  c.hold(true)
  await second
  assert.ok(two.aborted)
  assert.equal(c.key(),null)
  assert.equal(c.busy(),true)
  let calls=0
  await c.start('held',()=>{calls++},()=>errors.push('held'))
  assert.equal(calls,0)
  c.hold(false)
  assert.deepEqual(errors,[])
  await c.start('err',async()=>{throw Error('offline')},()=>errors.push('current'))
  assert.deepEqual(errors,['current'])
  off()
  assert.ok(seen.includes('two'))
})

test('auto-read only a new completed reply in this visible conversation once',()=>{
  const cursor={}
  const facts=(n,time,openTurn)=>({
    turns:new Map([[n,{turn:n,end:{seq:n*5,time}}]]),openTurn,closingReplies:new Map([[n,'reply '+n]]),
  })
  const next=(n,time,enabled=true,visible=true,sid='nova',open)=>newReply(cursor,sid,facts(n,time,open),enabled,visible,100)
  assert.equal(next(1,101),undefined)
  assert.equal(next(2,98),undefined)
  assert.deepEqual(next(3,104),{turn:3,text:'reply 3'})
  assert.equal(next(3,104),undefined)
  assert.equal(next(4,105,true,false),undefined)
  assert.equal(next(4,105),undefined)
  assert.equal(next(5,106,true,true,'nova',6),undefined)
  assert.equal(next(6,106,false),undefined)
  assert.equal(next(6,106),undefined)
  assert.equal(next(7,108,true,true,'other'),undefined)
  assert.equal(next(7,108,true,true,'nova'),undefined)
})

test('local clip rejects bad requests before spawning and drops a stopped synthesis',async()=>{
  const sender=new EventEmitter()
  for (const text of [null,'','\0','x'.repeat(1601),12]) {
    assert.equal(await localClip(sender,{text,id:3}),null)
  }
  const job=localClip(sender,{id:1,text:'Hello'})
  await localClip(sender,{id:1,stop:true})
  assert.equal(await job,null)
  assert.equal(sender.listenerCount('destroyed'),0)
})
