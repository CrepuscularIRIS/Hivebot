import test from 'node:test'
import assert from 'node:assert/strict'
import {visualLoop} from './visual-loop.mjs'

function setup(native=true){
  let time=0
  const start=visualLoop(()=>time)
  const call=(method,args={},scope='agent',kind='foreground')=>start(
    {method,kind,provider:native?'cua-driver':'cua'},
    native?{pid:22,window_id:42,...args}:{params:{appHandle:'app',windowId:42,...args}},
    scope)
  const see=(part='a',args={},scope)=>call(native?'get_window_state':'screenshot',args,scope)
    .finish(true,{mediaType:'image/png',attachmentId:'sha256:'+part.repeat(64)})
  function repeat(method='click',args={}){
    see()
    for(let i=0;i<3;i++){
      call(method,args).finish(true)
      see()
    }
  }
  return {call,see,repeat,expire:()=>{time+=60_001}}
}

for(const [native,method] of [[true,'click'],[true,'bring_to_front'],[true,'press_key'],[false,'activate'],[false,'scroll']]){
  test(method+' requires matching actions, target, session and unchanged frames',()=>{
    const {call,see,repeat}=setup(native)
    repeat(method,{x:33,y:44})
    see()
    assert.match(call(method,{y:44,x:33}).blocked,/Three identical/)
    for(const alt of [native?{pid:2}:{appHandle:'different'},native?{window_id:55}:{windowId:55}])
      assert(!call(method,{x:33,y:44,...alt}).blocked)
    assert(!call(method,{x:33,y:44},'different').blocked)
    assert(call(method,{x:33,y:44}).blocked)
    see('b')
    assert(!call(method,{x:33,y:44}).blocked)
  })
}

test('no invisible captures or assumptions from a missing, failed or stale observation',()=>{
  for(const reset of [
    ({call})=>call('get_window_state').finish(true,{attachmentId:'opaque',mediaType:'image/png'}),
    ({call})=>call('get_window_state').finish(false),
    ({call})=>call('get_window_state').finish(true),
    ({call})=>call('type_text',{text:'test'}),
    ({call})=>call('click',{x:2}).finish(true),
    ({expire})=>expire(),
  ]){
    const fixture=setup()
    fixture.repeat()
    reset(fixture)
    assert(!fixture.call('click').blocked)
  }
})

test('never infer three actions between observations or reuse a stale asynchronous result',()=>{
  const {call,see}=setup()
  see()
  for(let i=0;i<4;i++)call('click').finish(true)
  see()
  const pending=call('click')
  see('b')
  pending.finish(true)
  see('b')
  for(let i=0;i<3;i++){call('click').finish(true);see('b')}
  assert(call('click').blocked)
  assert(!call('click',{x:17}).blocked)
})
