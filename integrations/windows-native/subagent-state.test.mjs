import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { subagentState } from './subagent-state.mjs'

function setup() {
  const ctx=new EventEmitter()
  const rt={ctx,agentOf:root=>root==='root'?'agent':undefined}
  const base={parentId:'root',depth:1,mode:'continuable',status:'inactive',transcriptAvailable:true}
  const describe=subagentState(rt)
  const read=async (rows,signal=new AbortController().signal)=>
    (await describe({sessionId:'root',descendants:rows.map(row=>({...base,title:row.id,...row}))},signal)).rows
  const send=(event,id,runId,stopReason,parentSessionId='root')=>
    ctx.emit('subagent/'+event,{id,runId,parentSessionId,stopReason,lastAssistantMessage:'private'})
  return {rt,read,send}
}

test('resumes ignore stale, wrong-parent and duplicate end events and omit message content',async()=>{
  const {send,read}=setup()
  send('start','a',1)
  send('start','a',2)
  send('end','a',1,'completed')
  send('end','a',2,'error','another')
  const [running]=await read([{id:'a',status:'running'}])
  assert.equal(running.status,'running')
  assert.ok(running.ms>=0)
  send('end','a',2,'error')
  send('end','a',2,'completed')
  const rows=await read([{id:'a',error:'private',output:'private'}])
  assert.equal(rows[0].status,'failed')
  assert.equal(JSON.stringify(rows).includes('private'),false)
})

test('live outcomes stay separate and transcript restrictions override events',async()=>{
  const {send,read}=setup()
  const ids=['aborted','interrupted','completed','max-tokens','other']
  for (const id of ids) {
    send('start',id,1)
    send('end',id,1,id)
  }
  const rows=await read(ids.map(id=>({id})))
  assert.deepEqual(rows.map(r=>r.status),['stopped','stopped','done','limit','interrupted'])
  const hidden=await read([{id:'completed',external:true},{id:'other',transcriptAvailable:false},{id:'missing',mode:'unknown'}])
  assert.ok(hidden.every(r=>!r.open))
})

test('cold status requires a matching child header and explicit successful completion',async()=>{
  const {rt,read}=setup()
  rt.observeSession=async (id,reader)=>reader({
    header:{origin:id==='foreign'?'user':'subagent',parentSession:id==='wrong'?'elsewhere':'root'},
    projections:{values:{subagentTiming:{settledMs:817,lastTurnCompleted:{a:true,b:false}[id]}}}})
  const rows=await read(['a','b','c','foreign','wrong'].map(id=>({id})))
  assert.deepEqual(rows.map(r=>r.status),['done','interrupted','inactive','unavailable','unavailable'])
  assert.equal(rows[0].ms,817)
  assert.ok(!rows[3].open && !rows[4].open)
})

test('cancelled and reassigned sessions cannot return the previous result',async()=>{
  const {rt,read}=setup()
  await assert.rejects(read([{id:'a'}],AbortSignal.abort()),{name:'AbortError'})
  rt.observeSession=async()=>{rt.agentOf=()=> 'other'}
  await assert.rejects(read([{id:'a'}]),/Session changed/)
  rt.agentOf=()=>undefined
  await assert.rejects(read([]),/Session unavailable/)
})

test('a missing projection does not hide live or completed siblings',async()=>{
  const {rt,read,send}=setup()
  rt.observeSession=async (id,reader)=>{
    if (id==='broken') throw Error('private filesystem detail')
    return reader({header:{origin:'subagent',parentSession:'root'},
      projections:{values:{subagentTiming:{lastTurnCompleted:true}}}})
  }
  send('start','live',1)
  const rows=await read([{id:'broken'},{id:'live',status:'running'},{id:'done'}])
  assert.deepEqual(rows.map(r=>r.status),['unavailable','running','done'])
  assert.ok(!rows[0].open && !JSON.stringify(rows).includes('private'))
})

test('projection isolation still propagates cancellation',async()=>{
  const {rt,read}=setup()
  rt.observeSession=async()=>{throw new DOMException('closed','AbortError')}
  await assert.rejects(read([{id:'exiting'}]),{name:'AbortError'})
})
