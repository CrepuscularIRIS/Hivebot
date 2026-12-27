import { test } from 'node:test'
import assert from 'node:assert/strict'
import { spaceControls } from './spaces.mjs'

const id='1234567890abcdef'
function harness() {
  const state={context:{host:{},frame:{},attempt:1},time:0,status:'idle',starts:[],probes:0}
  const handle=spaceControls({
    current:()=>state.context,now:()=>state.time,restart:key=>state.starts.push(key),
    read:async request=>request.id===id ? {active:'main'} : {error:'missing'},
    probe:async()=>{state.probes++;state.duringProbe?.();return state.status},
  })
  state.prepare=()=>handle(null,{op:'prepare',id})
  state.send=(confirmation,key=id)=>handle(null,{op:'switch',id:key,confirmation})
  state.handle=req=>handle(null,req)
  return state
}

test('requires a trusted live frame and a known registry ID',async()=>{
  const h=harness()
  assert.equal((await h.handle({op:'activate',id})).error,'unknown')
  assert.equal((await h.handle({op:'prepare',id:'../team'})).error,'unknown')
  assert.equal((await h.handle({op:'prepare',id:'eeeeeeeeeeeeeeee'})).error,'missing')
  h.context=null
  assert.equal((await h.prepare()).error,'unavailable')
  assert.equal(h.probes,0)
})
test('switch reconfirms idleness and commits only once',async()=>{
  const h=harness()
  const {confirmation}=await h.prepare()
  assert.deepEqual(await h.send(confirmation),{switching:true})
  assert.equal((await h.send(confirmation)).error,'unavailable')
  assert.deepEqual(h.starts,[id])
  assert.equal(h.probes,2)
})
test('busy, read-only, unknown or lost host invalidates the switch',async()=>{
  for(const status of ['busy','readonly','unknown']){
    const h=harness()
    const {confirmation}=await h.prepare()
    h.status=status
    assert.equal((await h.send(confirmation)).error,status)
    h.status='idle'
    assert.equal((await h.send(confirmation)).error,'expired')
    assert.deepEqual(h.starts,[])
  }
  const h=harness()
  h.duringProbe=()=>{h.context=null}
  assert.equal((await h.prepare()).error,'unavailable')
})
test('confirmation bound to space, host, attempt, frame and deadline even during second probe',async()=>{
  for(const field of ['host','attempt','frame','target','time','delay']){
    const h=harness()
    const {confirmation}=await h.prepare()
    if(field==='time')h.time=30000
    else if(field==='delay')h.duringProbe=()=>{h.time=30001}
    else if(field!=='target')h.context={...h.context,[field]:{}}
    assert.equal((await h.send(confirmation,field==='target'?'main':id)).error,'expired')
    assert.deepEqual(h.starts,[])
  }
})
