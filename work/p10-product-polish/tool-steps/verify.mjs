import assert from 'node:assert/strict'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { awaitingAnswer, insertSteps } from '../../../integrations/rakazo/tool-trace.mjs'
const read = name => import(pathToFileURL(resolve(process.argv[2],name)))
const kit=await read('tool-steps.mjs')
const {normalizeToolActivityEnabled}=await read('helper.mjs')
assert.equal(kit.LIVE_TOOL_STEP_WINDOW,6)
for(const v of [null,'off','yes','1',undefined])assert.equal(normalizeToolActivityEnabled(v),false)
assert.equal(normalizeToolActivityEnabled(' ON '),true)
const tool=(callId,name,extra={})=>({kind:'tool',turn:5,
  block:{callId,name,phase:'result',callTime:100,time:104,content:'PRIVATE',argsRaw:'PRIVATE',...extra}})
const tail={kind:'turn-tail',turn:5,turnInfo:{start:{seq:1,time:1},end:{seq:50,time:65001}}}
const rows=[tool(0,'write',{phase:'preparing'}),tool(1,'read_file'),tool(1,'read_file'),
  tool(2,'read_file'),tool(3,'read_file',{isError:true,error:{code:'FS_NOT_FOUND',message:'PRIVATE'}}),
  tool(4,'run_code',{subCalls:[{name:'read',phase:'result',content:'PRIVATE'},
    {name:'list_bots',phase:'result',isError:true}]}),
  tool(5,'another',{phase:'start'}),
  {kind:'deliverables',turn:5,seq:48,files:[{index:0,path:'folder/notes.md'}]}]
const before=structuredClone(rows)
const run=(input,turn=5,sid='a')=>insertSteps(input,turn,sid,kit)
const live=run(rows)
assert.equal(run(rows),live)
assert.deepEqual(rows,before)
assert.deepEqual(live.filter(r=>r.kind!=='tool-steps'),rows)
assert.equal(live[0],rows[0])
const trace=live[1]
assert.equal(trace.count,5)
assert.equal(trace.live,true)
assert.equal(trace.steps.length,4)
assert.equal(trace.steps[0].label,'Read file')
assert.equal(trace.steps[0].count,2)
assert.equal(trace.steps[0].ms,8)
assert.equal(trace.steps[1].code,'FS_NOT_FOUND')
assert.equal(trace.steps[2].nested[1].status,'error')
assert.equal(trace.steps.at(-1).status,'running')
assert.equal(trace.files[0].name,'notes.md')
assert(!JSON.stringify(trace).includes('PRIVATE'))
assert.notEqual(run(rows,5,'b')[1].key,trace.key)
assert.deepEqual(run(rows,7),rows)
const done=run([...rows,tail])[1]
assert.equal(done.status,'done')
assert.equal(done.steps.at(-1).status,'unknown')
assert.equal(kit.formatCompactDuration(done.duration),'1m 05s')
for(const [flag,state] of [['failed','failed'],['aborted','stopped']]){
  const ended=run([...rows,{...tail,turnInfo:{[flag]:true}}])[1]
  assert.equal(ended.status,state)
  assert.equal(ended.duration,undefined)
}
assert.deepEqual(run([tool(1,'read',{phase:'preparing'})]).map(r=>r.kind),['tool'])
const multi=run([...rows,tail,{...tool(1,'read_file'),turn:6}],6)
assert.deepEqual(multi.filter(r=>r.kind==='tool-steps').map(r=>r.count),[5,1])
const many=Array.from({length:2048},(_,i)=>tool(i+1,'read_file'))
assert.equal(run(many)[0].steps[0].count,2048)
console.log('PASS pinned activity opt-in, 6 live rows, durations, 2048 repeated reads, no argument or response content')
console.log('PASS pending, open, settled, failed, stopped and unknown turns, duplicate IDs, code children, delivery and session separation')
const {cardIds}=run([tool('card','ask_user'),tail])[0]
for (const kind of ['questions','views']){
  const check=card=>awaitingAnswer({[kind]:{a:card}},'a',cardIds)
  assert.equal(check({callId:'card'}),true)
  assert.equal(check({callId:'card',callSessionId:'other'}),false)
  assert.equal(check({callId:'old'}),false)
  assert.equal(check(undefined),false)
}
console.log('PASS open card versus closed turn, stale form and different session')
const redacted=run([tool(1,'read',{error:{code:'SECRET_ON_FAIL',message:'PRIVATE'}}),tail])[0]
assert.equal(redacted.steps[0].status,'error')
assert.equal(redacted.steps[0].code,undefined)
assert(!JSON.stringify(redacted).includes('SECRET_ON_FAIL'))
const unknown=run([tool(1,'read',{callTime:null}),{...tail,turnInfo:{start:{seq:2,time:3},end:{seq:2,time:3}}}])[0]
assert.equal(unknown.duration,undefined)
assert.equal(unknown.steps[0].ms,undefined)
assert.equal(run([tool(1,'read'),{kind:'turn-status',statusKind:'max-tokens',turn:5},tail])[0].status,'limited')
assert.equal(run([{kind:'assistant',turn:5,texts:['text']},tail]).length,2)
console.log('PASS unrecognized error redaction, partial history with unavailable timings, truncated turn and text-only message')
