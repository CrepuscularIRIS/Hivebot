import {test} from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {routineMentions} from './routine-mentions.mjs'

function fixture(t){
  const db=new DatabaseSync(':memory:')
  t.after(()=>db.close())
  const rt={chatOwners:new Map([['one','a'],['two','b']]),pastOwners:new Map(),
    botOf:id=>['a','b'].includes(id)?{id,name:id.toUpperCase()}:null,
    chatOf:id=>id==='a'?'one':'two',roomOf:()=>null,groupVaultMask:()=>text=>text.replace('hidden','*'),
    hivePageStore:()=>({withReceipts:fn=>fn(db)})}
  const rows=['one','two'].map((sessionId,i)=>({id:'task-'+i,title:'Daily',prompt:'hidden token',
    target:{kind:'session',sessionId},status:'active',kind:'daily',time:'09:00'}))
  const calls=[]
  const env={clock:0,after:()=>{},lease:true,rt,rows,calls}
  const service={catalog:async()=>rows,run:async({id})=>{calls.push(id);return env.after(id)??{id}}}
  const make=()=>routineMentions(rt,()=>service,s=>s.replace('token','***'),
    {buildComposerMentionOptions:({routines})=>routines},()=>env.clock)
  let handle=make()
  const send=(action,args={})=>handle({chat:'a',action:'mention-'+action,...args},()=>assert.ok(env.lease))
  async function pick(){
    const {rows}=await send('list')
    const items=rows.map(({id,revision})=>({id,revision}))
    return items
  }
  async function review(items){
    items??=await pick()
    const {clientNonce,rows}=await send('preview',{items})
    assert.ok(rows.every(row=>row.prompt==='* ***'))
    return {clientNonce,items,confirm:true}
  }
  return Object.assign(env,{send,pick,review,restart:()=>{handle=make()}})
}

test('mention discovery limits targets to current private sessions and never exposes prompts',async t=>{
  const f=fixture(t)
  const bad=[{mode:'script'},{status:'paused'},{target:{kind:'room'}},{computerPromptHash:'abc'}]
  f.rows.push(...bad.map((patch,i)=>({...f.rows[0],id:'skip'+i,...patch})))
  f.rt.pastOwners.set('two','b')
  const {rows}=await f.send('list')
  assert.deepEqual(rows.map(r=>r.bot),['A'])
  assert.ok(!JSON.stringify(rows).includes('token'))
  await assert.rejects(f.send('list',{chat:'outside'}))
})
test('manual text, forged controls, removed selections and stale second task cannot deliver the first',async t=>{
  const f=fixture(t)
  const req=await f.review()
  for(const patch of [{chat:'b'},{items:[]},{confirm:false},{prompt:'override'},{items:['@Daily']}]){
    await assert.rejects(f.send('run',{...req,...patch}))
  }
  f.rows[1].title='Changed'
  await assert.rejects(f.send('run',req))
  await assert.rejects(f.send('preview',req))
  assert.deepEqual(f.calls,[])
})
test('dismissed, expired, revoked and restarted previews do not dispatch',async t=>{
  const f=fixture(t)
  for(const action of ['dismiss','expired','restarted','revoked']){
    const req=await f.review()
    if(action==='dismiss')await f.send('dismiss',req)
    if(action==='expired')f.clock+=300000
    if(action==='restarted')f.restart()
    if(action==='revoked')f.lease=false
    await assert.rejects(f.send('run',req))
  }
  assert.equal(f.calls.length,0)
})
test('same pick runs once, saved request cannot extend or reorder after restart',async t=>{
  const f=fixture(t)
  const items=await f.pick()
  const req=await f.review([...items,items[0]])
  assert.deepEqual(await f.send('run',req),{sent:2,state:'delivered'})
  f.restart()
  assert.equal((await f.send('run',req)).sent,2)
  await assert.rejects(f.send('run',{...req,items:items.reverse()}))
  assert.deepEqual(f.calls,['task-0','task-1'])
})
test('interrupted multi-run reports exact accepted prefix and never resends',async t=>{
  for(const state of ['unknown','stopped','pending']){
    const f=fixture(t)
    const req=await f.review()
    f.after=id=>{
      if(state==='stopped')f.rt.pastOwners.set('two','b')
      if(id==='task-1'){
        if(state==='unknown')throw Error('lost')
        return {code:'schedule_execution_pending'}
      }
    }
    const reply=await f.send('run',req)
    assert.deepEqual(reply,{sent:1,state})
    f.restart()
    assert.deepEqual(await f.send('run',req),reply)
    assert.equal(f.calls.length,state==='stopped'?1:2)
  }
})

test('status only reads an exact receipt, including after restart and catalog changes',async t=>{
  const f=fixture(t)
  const req=await f.review()
  const {items,clientNonce}=req
  const query={items,clientNonce}
  await assert.rejects(f.send('status',req))
  assert.deepEqual(await f.send('status',query),{sent:0,state:'missing'})
  assert.deepEqual(f.calls,[])
  assert.equal((await f.send('run',req)).state,'delivered')
  f.restart()
  f.rows.length=0
  assert.deepEqual(await f.send('status',query),{sent:2,state:'delivered'})
  await assert.rejects(f.send('status',{...query,chat:'b'}))
  await assert.rejects(f.send('status',{...query,items:[...items].reverse()}))
  f.lease=false
  await assert.rejects(f.send('status',query))
  assert.deepEqual(f.calls,['task-0','task-1'])
})

test('uncertain delivery lookup reports only confirmed prefix and cannot resume a batch',async t=>{
  const f=fixture(t)
  const req=await f.review()
  f.after=id=>{if(id==='task-1')throw Error('unconfirmed')}
  await f.send('run',req)
  f.restart()
  const {items,clientNonce}=req
  for(let i=0;i<2;i++)assert.deepEqual(await f.send('status',{items,clientNonce}),{sent:1,state:'unknown'})
  assert.equal(f.calls.length,2)
})

test('changed selection is a definitive preflight refusal, not an uncertain delivery',async t=>{
  const f=fixture(t)
  const req=await f.review()
  f.rows[1].title='Revised'
  await assert.rejects(f.send('run',req),e=>e.code==='bot/stale'&&e.details?.taskPicksRejected===true)
  assert.deepEqual(f.calls,[])
  const {items,clientNonce}=req
  assert.deepEqual(await f.send('status',{items,clientNonce}),{sent:0,state:'missing'})
})
