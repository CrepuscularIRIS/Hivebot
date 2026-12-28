import {test} from 'node:test'
import assert from 'node:assert/strict'
import {trackHold,readHold,writeHold,followHold} from './hold-dictation.mjs'

function gesture(){
  let time=0
  const log=[],view=new EventTarget()
  view.document=new EventTarget()
  const end=trackHold(view,{pointerId:9,clientY:110},kind=>log.push(kind),()=>log.push('locked'),()=>time)
  return {log,end,send:(type,ms,options={})=>{
    time=ms
    view.dispatchEvent(Object.assign(new Event(type),{pointerId:9,...options}))
  },hide:()=>{
    view.document.hidden=true
    view.document.dispatchEvent(new Event('visibilitychange'))
  }}
}

test('no browser, no credential or speech settings required',()=>{
  assert.equal(readHold(),false)
  assert.equal(writeHold(true),false)
  assert.equal(followHold(()=>assert.fail()),undefined)
})
test('349ms cancels, 350ms finishes once, foreign pointer is ignored',()=>{
  for(const [ms,result] of [[349,'tap'],[350,'finish']]){
    const {log,send}=gesture()
    send('pointermove',10,{pointerId:1,clientY:0})
    send('pointerup',12,{pointerId:1})
    send('pointermove',16,{clientY:47})
    send('pointerup',ms)
    send('pointerup',ms+100)
    send('blur',ms+200)
    assert.deepEqual(log,[result])
  }
})
test('64px locks once, release does not transcribe. Escape, hiding and focus loss cancel',()=>{
  for(const reason of ['blur','pointercancel','keydown','hidden']){
    const {log,send,hide}=gesture()
    send('pointermove',30,{clientY:46})
    send('pointermove',450,{clientY:30})
    send('pointerup',500)
    send('keydown',520,{key:'Enter'})
    assert.deepEqual(log,['locked'])
    if(reason==='hidden')hide()
    else send(reason,600,{key:'Escape'})
    send('pointerup',700)
    assert.deepEqual(log,['locked','cancel'])
  }
})
test('unmount detaches the old gesture before a new recording',()=>{
  const {log,send,end,hide}=gesture()
  end()
  hide()
  send('pointerup',580)
  send('blur',660)
  assert.deepEqual(log,[])
})
